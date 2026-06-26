"""Ingestion: read documents of any type, split them, and store them.

Pipeline per file:  convert to text (markitdown) -> chunk -> store in ChromaDB.
"""
import re
import sys
from pathlib import Path

from markitdown import MarkItDown

import config
from store import get_collection

# markitdown handles PDF, Word, PowerPoint, Excel, HTML, CSV, JSON, images
# (OCR), audio transcripts, and plain text/Markdown — one converter for all.
_converter = MarkItDown()

# File types we attempt to ingest. markitdown decides the right reader by
# extension; anything unknown is skipped with a warning.
SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".txt", ".md", ".markdown", ".html", ".htm", ".csv", ".json",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".epub", ".xml", ".rtf",
}


def to_text(path: Path) -> str:
    """Convert any supported document to plain text."""
    result = _converter.convert(str(path))
    return result.text_content or ""


def chunk_text(text, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    """Split text into overlapping chunks, respecting paragraph breaks."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, current = [], ""

    for para in paragraphs:
        # Hard-split any single paragraph that is larger than one chunk.
        while len(para) > size:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(para[:size])
            para = para[size - overlap:]

        if len(current) + len(para) + 2 <= size:
            current = f"{current}\n\n{para}" if current else para
        else:
            if current:
                chunks.append(current)
            current = para

    if current:
        chunks.append(current)

    return _add_overlap(chunks, overlap)


def _add_overlap(chunks, overlap):
    """Prepend the tail of each chunk to the next, for retrieval continuity."""
    if overlap <= 0 or len(chunks) <= 1:
        return chunks
    out = [chunks[0]]
    for prev, cur in zip(chunks, chunks[1:]):
        out.append(prev[-overlap:] + "\n\n" + cur)
    return out


def _gather_files(target: Path):
    if target.is_file():
        return [target]
    return [p for p in target.rglob("*")
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS]


def ingest(target: Path = config.DOCS_DIR):
    """Ingest a file or every supported file under a folder."""
    target = Path(target)
    if not target.exists():
        print(f"Path not found: {target}")
        return

    files = _gather_files(target)
    if not files:
        print(f"No supported documents found in {target}")
        return

    collection = get_collection()
    total_chunks = 0

    for path in files:
        rel = str(path.relative_to(config.BASE_DIR) if config.BASE_DIR in path.parents else path)
        try:
            text = to_text(path)
        except Exception as exc:  # noqa: BLE001 - skip unreadable files, keep going
            print(f"  ! skipped {rel}: {exc}")
            continue

        chunks = chunk_text(text)
        if not chunks:
            print(f"  - {rel}: no text extracted")
            continue

        # Replace any previous version of this file, then add fresh chunks.
        collection.delete(where={"source": rel})
        collection.add(
            ids=[f"{rel}::{i}" for i in range(len(chunks))],
            documents=chunks,
            metadatas=[{"source": rel, "chunk": i} for i in range(len(chunks))],
        )
        total_chunks += len(chunks)
        print(f"  + {rel}: {len(chunks)} chunks")

    print(f"\nDone. {len(files)} file(s), {total_chunks} chunks indexed.")


if __name__ == "__main__":
    ingest(Path(sys.argv[1]) if len(sys.argv) > 1 else config.DOCS_DIR)
