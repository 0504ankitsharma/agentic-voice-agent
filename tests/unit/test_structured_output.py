from app.models.schemas import SessionState
from app.utils.structured_output import StructuredOutputParser


def test_structured_output_parser_valid_json() -> None:
    raw = '{"response_text":"Namaste","intent":"verification","next_state":"verification","ask_commitment":false,"ask_callback":false}'
    parsed = StructuredOutputParser.parse(raw)
    assert parsed is not None
    assert parsed['intent'] == 'verification'


def test_structured_output_parser_fenced_json() -> None:
    raw = '```json\n{"response_text":"ok","intent":"reminder","next_state":null,"ask_commitment":true,"ask_callback":false}\n```'
    parsed = StructuredOutputParser.parse(raw)
    assert parsed is not None
    assert parsed['ask_commitment'] is True


def test_structured_output_parser_invalid_returns_none() -> None:
    parsed = StructuredOutputParser.parse('not-json-output')
    assert parsed is None
