"""
Configuration settings for the RAG chatbot.

Modify these settings to customize the chatbot for different texts.
"""
from pathlib import Path

# File paths
SCRIPT_DIR = Path(__file__).parent
TEXT_FILE = SCRIPT_DIR / "source.txt"  # Change this to your source file (.txt, .md, .pdf, .docx)
DB_PATH = SCRIPT_DIR / "rag_db"  # Database directory name

# Embedding settings
EMBEDDING_MODEL = "gemini-embedding-2-preview"
CHUNK_SIZE = 3000  # Target characters per chunk (~750 tokens)
OVERLAP_SIZE = 200  # Character overlap between chunks
EMBEDDING_BATCH_SIZE = 100  # Chunks per embedding API call

# Retrieval settings
N_RESULTS = 15  # Number of chunks to retrieve for each query

# Generation settings
GENERATION_MODEL = "gemini-3.1-flash-lite-preview"
MAX_RETRIES = 3  # Retry attempts for API calls
CONVERSATION_HISTORY_LENGTH = 3  # Number of recent Q&A pairs to remember

# ChromaDB collection name
COLLECTION_NAME = "documents"  # Change this for different projects

# System prompt for the chatbot
SYSTEM_PROMPT = """You are a knowledgeable assistant. Answer questions accurately using the provided context.

{history_context}Context:
{context}

Current question: {question}

Instructions:
- Provide a detailed, comprehensive answer
- Use specific details from the context
- If the question refers to previous conversation, use the history to understand what the user is asking about
- If the context doesn't fully answer the question, say so clearly

Answer:"""

# Customize the system prompt for different use cases:
# - Change the assistant description to match your subject matter
# - Modify the instructions as needed
# - Keep the {history_context}, {context}, and {question} placeholders
