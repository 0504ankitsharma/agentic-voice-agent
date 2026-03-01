from datetime import datetime, timedelta

from app.models.schemas import CallbackScheduleData


class CallbackParser:
    def parse(self, text: str) -> CallbackScheduleData | None:
        lowered = text.lower()
        if not any(k in lowered for k in ('call later', 'callback', 'baad', 'later', 'kal')):
            return None

        now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
        scheduled = now + timedelta(hours=2)

        if 'tomorrow' in lowered or 'kal' in lowered:
            scheduled = scheduled + timedelta(days=1)

        if 'morning' in lowered or 'subah' in lowered:
            scheduled = scheduled.replace(hour=10)
        elif 'evening' in lowered or 'shaam' in lowered:
            scheduled = scheduled.replace(hour=18)

        return CallbackScheduleData(scheduled_at=scheduled, confidence=0.62)
