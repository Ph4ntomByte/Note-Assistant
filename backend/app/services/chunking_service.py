from typing import List
from app.services.config_service import ConfigService


class ChunkingService:

    @staticmethod
    def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        if not text or len(text) == 0:
            return []

        config = ConfigService().get()
        if chunk_size is None:
            chunk_size = config["chunk_size"]
        if overlap is None:
            overlap = config["overlap"]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            if end < len(text):
                last_space = text.rfind(' ', start, end)
                if last_space > start:
                    end = last_space

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - overlap if end < len(text) else end

        return chunks if chunks else [text]