import asyncio
import logging

from app.adapters.deepgram_stream import DeepgramStreamingClient
from app.adapters.elevenlabs_stream import ElevenLabsStreamingClient
from app.adapters.gemini_client import GeminiClient
from app.adapters.sentiment import SentimentAnalyzer
from app.adapters.twilio_stream import TwilioStreamAdapter
from app.core.config import settings
from app.engine.barge_in import BargeInController
from app.engine.behavior_policy import BehaviorPolicy
from app.engine.callback_parser import CallbackParser
from app.engine.commitment_parser import CommitmentParser
from app.engine.state_machine import ConversationStateMachine
from app.middleware.compliance_guardrail import ComplianceGuardrail
from app.models.schemas import SessionContext, SessionState
from app.repositories.session_repository import SessionRepository

logger = logging.getLogger(__name__)


class ConversationOrchestrator:
    def __init__(self, repository: SessionRepository):
        self.deepgram = DeepgramStreamingClient()
        self.gemini = GeminiClient()
        self.tts = ElevenLabsStreamingClient()
        self.state_machine = ConversationStateMachine()
        self.sentiment = SentimentAnalyzer()
        self.guardrail = ComplianceGuardrail()
        self.behavior = BehaviorPolicy(settings.behavior_repetition_similarity_threshold)
        self.barge_in = BargeInController()
        self.commitment_parser = CommitmentParser()
        self.callback_parser = CallbackParser()
        self.repository = repository

        self.agent_speaking = False
        self._send_lock = asyncio.Lock()

    async def run(self, twilio: TwilioStreamAdapter, context: SessionContext) -> None:
        await self.deepgram.connect()
        await self.repository.store_context(context)

        transcripts_task = asyncio.create_task(self._consume_transcripts(twilio, context))

        try:
            while True:
                event = await twilio.recv_event()
                etype = event.get('event')

                if etype == 'start':
                    twilio.stream_sid = event.get('start', {}).get('streamSid')
                    context.stream_sid = twilio.stream_sid or context.stream_sid
                    if twilio.stream_sid:
                        await self.repository.attach_stream_sid(context.call_session_id, twilio.stream_sid)
                    await self.repository.append_audit(context.tenant_id, context.call_session_id, 'call_started', event)
                    await self._speak_text(twilio, 'Namaste, kya main account holder se baat kar rahi hoon?', context)

                elif etype == 'media':
                    chunk = twilio.decode_inbound_audio(event)
                    if chunk:
                        await self.deepgram.send_audio(chunk)

                elif etype == 'stop':
                    await self.repository.append_audit(context.tenant_id, context.call_session_id, 'call_stopped', event)
                    break

        finally:
            transcripts_task.cancel()
            await self.deepgram.close()
            await self.repository.close_call(context.call_session_id, outcome_code='call_ended', end_reason='remote_stop')

    async def _consume_transcripts(self, twilio: TwilioStreamAdapter, context: SessionContext) -> None:
        async for transcript in self.deepgram.transcripts():
            await self.repository.push_transcript_turn(context, 'customer', transcript.text)

            sentiment = self.sentiment.score(transcript.text)
            context.sentiment = sentiment
            context.last_user_text = transcript.text
            await self.repository.save_sentiment(context.tenant_id, context.call_session_id, sentiment)

            decision = self.barge_in.evaluate(transcript, self.agent_speaking)
            if decision.should_interrupt:
                await twilio.clear_outbound_buffer()
                context.interruption_active = True
                await self.repository.append_audit(
                    context.tenant_id,
                    context.call_session_id,
                    'barge_in',
                    {'reason': decision.reason, 'text': transcript.text},
                )

            if not transcript.is_final:
                continue

            context.objection_class = self.behavior.classify_objection(transcript.text)
            if context.objection_class == 'hostile':
                context.hostility_turns += 1
            else:
                context.hostility_turns = max(0, context.hostility_turns - 1)

            context.state = self.state_machine.next_state(context.state, transcript.text)
            context.turns += 1

            commitment = self.commitment_parser.parse(transcript.text)
            if commitment:
                await self.repository.save_commitment(context.tenant_id, context.call_session_id, commitment)
                context.state = SessionState.COMMITMENT_CAPTURE
            elif context.state == SessionState.CALLBACK_SCHEDULING:
                callback = self.callback_parser.parse(transcript.text)
                if callback:
                    await self.repository.save_callback(context.tenant_id, context.call_session_id, callback)
                    context.callback_requested = True
                    confirm_text = (
                        'Theek hai, maine callback schedule kar diya hai '
                        f"{callback.scheduled_at.strftime('%d %b %Y %I:%M %p')} IST par."
                    )
                    await self.repository.push_transcript_turn(context, 'agent', confirm_text)
                    await self._speak_text(twilio, confirm_text, context)
                    context.state = SessionState.END_CALL

            if context.state == SessionState.END_CALL:
                await self._speak_text(twilio, 'Dhanyavaad. Main aapka samay appreciate karti hoon. Namaste.', context)
                break

            await self._generate_and_speak(twilio, context)
            await self.repository.store_context(context)

    async def _generate_and_speak(self, twilio: TwilioStreamAdapter, context: SessionContext) -> None:
        system_prompt = self.behavior.system_prompt(context)
        constraints = self.behavior.response_constraints(context.state, context.objection_class)
        prompt = (
            f'{constraints}\n'
            f'Customer said: {context.last_user_text}\n'
            f'Previous agent line: {context.last_agent_text}\n'
            f'Hostility turns: {context.hostility_turns}'
        )
        plan = await self.gemini.generate_structured_turn(system_prompt, prompt)
        text = plan.response_text.strip() or 'Main aapki baat samajh rahi hoon. Kya aap ek payment plan confirm karna chahenge?'
        text = self.behavior.enforce_non_repetition(context, text)
        guardrail = self.guardrail.enforce(text)
        safe_text = guardrail.rewritten_text

        if not guardrail.allowed:
            await self.repository.append_audit(
                context.tenant_id,
                context.call_session_id,
                'guardrail_rewrite',
                {'reason': guardrail.reason, 'original': text, 'rewritten': safe_text},
            )

        await self.repository.push_transcript_turn(context, 'agent', safe_text)
        await self._speak_text(twilio, safe_text, context)
        context.last_agent_text = safe_text
        context.last_agent_intent = plan.intent

        if plan.next_state:
            try:
                context.state = SessionState(plan.next_state)
            except ValueError:
                pass

    async def _speak_text(self, twilio: TwilioStreamAdapter, text: str, context: SessionContext) -> None:
        async with self._send_lock:
            self.agent_speaking = True
            try:
                async for audio_chunk in self.tts.stream_tts(text):
                    encoded = twilio.encode_outbound_audio(audio_chunk)
                    await twilio.send_audio_frame(encoded)
            finally:
                self.agent_speaking = False
                context.interruption_active = False
