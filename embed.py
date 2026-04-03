"""Create vector embeddings from a text file and store in ChromaDB."""

import argparse
import logging
import os
import sys
import time
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai
from tqdm import tqdm

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
log = logging.getLogger(__name__)


def get_api_key() -> str:
    """Load API key from environment."""
    load_dotenv()
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        log.error("GOOGLE_API_KEY not set. Create a .env file with: GOOGLE_API_KEY=your-key")
        sys.exit(1)
    return api_key


def load_text(path: Path) -> str:
    """Read text from .txt, .md, .pdf, or .docx files."""
    if not path.exists():
        log.error(f"File not found: {path}")
        sys.exit(1)

    suffix = path.suffix.lower()

    if suffix in (".txt", ".md"):
        return path.read_text(encoding="utf-8")

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            log.error("pypdf is required for PDF files: pip install pypdf")
            sys.exit(1)
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if suffix == ".docx":
        try:
            from docx import Document
        except ImportError:
            log.error("python-docx is required for .docx files: pip install python-docx")
            sys.exit(1)
        doc = Document(path)
        return "\n".join(para.text for para in doc.paragraphs if para.text.strip())

    log.error(f"Unsupported file type: {suffix}. Supported: .txt, .md, .pdf, .docx")
    sys.exit(1)


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """
    Split text into chunks at paragraph boundaries with overlap.

    Each chunk targets `chunk_size` characters. Adjacent chunks share
    `overlap` characters to preserve context.
    """
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]

    chunks = []
    lines = []
    size = 0

    for para in paragraphs:
        # If this paragraph would exceed the target, save current chunk
        if lines and size + len(para) + 1 > chunk_size:
            chunks.append("\n".join(lines))

            # Keep some lines for overlap
            overlap_lines = []
            overlap_size = 0
            for line in reversed(lines):
                if overlap_size + len(line) + 1 <= overlap:
                    overlap_lines.insert(0, line)
                    overlap_size += len(line) + 1
                else:
                    break

            lines = overlap_lines
            size = sum(len(line) + 1 for line in lines) - (1 if lines else 0)

        lines.append(para)
        size += len(para) + (1 if len(lines) > 1 else 0)

    if lines:
        chunks.append("\n".join(lines))

    return chunks


def embed_chunks(client: genai.Client, chunks: list[str]) -> list[list[float]]:
    """Embed text chunks in batches."""
    embeddings = []
    batch_size = config.EMBEDDING_BATCH_SIZE

    for i in tqdm(range(0, len(chunks), batch_size), desc="Embedding", unit="batch"):
        batch = chunks[i:i + batch_size]

        for attempt in range(config.MAX_RETRIES):
            try:
                response = client.models.embed_content(
                    model=config.EMBEDDING_MODEL,
                    contents=batch
                )
                embeddings.extend(e.values for e in response.embeddings)
                break
            except Exception as e:
                if attempt < config.MAX_RETRIES - 1:
                    log.warning(f"Batch failed, retrying ({attempt + 1}/{config.MAX_RETRIES})")
                    time.sleep(2)
                else:
                    log.error(f"Failed after {config.MAX_RETRIES} attempts: {e}")
                    sys.exit(1)

    return embeddings


def main():
    parser = argparse.ArgumentParser(description="Create vector embeddings from a text file")
    parser.add_argument("--text-file", type=Path, default=config.TEXT_FILE,
                        help=f"Source text file (default: {config.TEXT_FILE.name})")
    parser.add_argument("--db-path", type=Path, default=config.DB_PATH,
                        help=f"Database directory (default: {config.DB_PATH.name})")
    parser.add_argument("--collection", type=str, default=config.COLLECTION_NAME,
                        help=f"Collection name (default: {config.COLLECTION_NAME})")
    parser.add_argument("--chunk-size", type=int, default=config.CHUNK_SIZE,
                        help=f"Chunk size in chars (default: {config.CHUNK_SIZE})")
    parser.add_argument("--overlap", type=int, default=config.OVERLAP_SIZE,
                        help=f"Overlap size in chars (default: {config.OVERLAP_SIZE})")
    args = parser.parse_args()

    # Load and chunk
    text = load_text(args.text_file)
    chunks = chunk_text(text, args.chunk_size, args.overlap)
    log.info(f"Split into {len(chunks)} chunks")

    # Embed
    client = genai.Client(api_key=get_api_key())
    log.info(f"Embedding {len(chunks)} chunks (batch size: {config.EMBEDDING_BATCH_SIZE})")
    embeddings = embed_chunks(client, chunks)

    # Store
    log.info("Storing in database...")
    db = chromadb.PersistentClient(path=str(args.db_path))
    collection = db.get_or_create_collection(name=args.collection)
    collection.add(
        ids=[str(i) for i in range(len(chunks))],
        embeddings=embeddings,
        documents=chunks
    )

    log.info(f"Done! Saved to {args.db_path}")


if __name__ == "__main__":
    main()
