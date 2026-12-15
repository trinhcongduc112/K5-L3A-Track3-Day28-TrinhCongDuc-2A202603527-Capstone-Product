from pathlib import Path
from tempfile import TemporaryDirectory

from voice_agent.transcript import TranscriptLogger, read_transcript

from product import voice


def parse(transcript: str) -> dict:
    """Qua định dạng transcript JSONL của N26 trước khi trích slot."""
    with TemporaryDirectory() as directory:
        logger = TranscriptLogger("contract", Path(directory))
        logger.write("user", transcript)
        records = read_transcript(logger.path) if logger.path.exists() else []
    text = "\n".join(record["text"] for record in records if record["role"] == "user")
    return voice.parse(text)
