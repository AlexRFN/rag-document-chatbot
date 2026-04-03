"""Interactive Q&A chatbot using RAG."""

import argparse
import logging
import os
import sys
import time
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai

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


def embed(client: genai.Client, text: str) -> list[float] | None:
    """Convert text to embedding vector."""
    try:
        response = client.models.embed_content(
            model=config.EMBEDDING_MODEL,
            contents=text
        )
        return response.embeddings[0].values
    except Exception as e:
        log.error(f"Embedding failed: {e}")
        return None


def retrieve(collection, embedding: list[float]) -> str:
    """Find relevant chunks from the database."""
    results = collection.query(
        query_embeddings=[embedding],
        n_results=config.N_RESULTS,
        include=["documents"]
    )
    return "\n\n---\n\n".join(results["documents"][0])


def format_history(history: list[tuple[str, str]]) -> str:
    """Format recent conversation history."""
    if not history:
        return ""
    recent = history[-config.CONVERSATION_HISTORY_LENGTH:]
    formatted = "Previous conversation:\n"
    for q, a in recent:
        formatted += f"Q: {q}\nA: {a}\n\n"
    return formatted


def generate(client: genai.Client, context: str, question: str, history: list) -> str | None:
    """Generate answer using LLM."""
    prompt = config.SYSTEM_PROMPT.format(
        history_context=format_history(history),
        context=context,
        question=question
    )

    for attempt in range(config.MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model=config.GENERATION_MODEL,
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "503" in str(e) or "overloaded" in str(e).lower():
                log.warning(f"Server busy, retrying ({attempt + 1}/{config.MAX_RETRIES})")
                time.sleep(2)
            else:
                log.error(f"Generation failed: {e}")
                return None
    return None


def main():
    parser = argparse.ArgumentParser(description="Interactive Q&A chatbot using RAG")
    parser.add_argument("--db-path", type=Path, default=config.DB_PATH,
                        help=f"Database directory (default: {config.DB_PATH.name})")
    parser.add_argument("--collection", type=str, default=config.COLLECTION_NAME,
                        help=f"Collection name (default: {config.COLLECTION_NAME})")
    args = parser.parse_args()

    if not args.db_path.exists():
        log.error(f"Database not found at {args.db_path}. Run embed.py first.")
        sys.exit(1)

    client = genai.Client(api_key=get_api_key())
    db = chromadb.PersistentClient(path=str(args.db_path))
    collection = db.get_collection(name=args.collection)
    log.info(f"Loaded database from {args.db_path}")

    history = []

    print("\n=== RAG Chatbot ===")
    print("Ask me anything about your document!")
    print("(Type 'quit' to exit)\n")

    while True:
        question = input("You: ")

        if question.lower() == "quit":
            print("\nFarewell, friend!")
            break

        if not question.strip():
            continue

        embedding = embed(client, question)
        if embedding is None:
            continue

        context = retrieve(collection, embedding)
        answer = generate(client, context, question, history)

        if answer:
            print(f"\nAssistant: {answer}\n")
            history.append((question, answer))


if __name__ == "__main__":
    main()
