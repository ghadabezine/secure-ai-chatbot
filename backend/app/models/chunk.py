from typing import Any, TypedDict


class ChunkMetadata(TypedDict, total=False):
    source: str
    chunk_number: int
    page_number: int
    page_end: int


class RetrievedChunk(TypedDict, total=False):
    text: str
    source: str
    chunk_number: int | str
    page_number: int | None
    page_end: int | None
    distance: float | None
    metadata: dict[str, Any]
