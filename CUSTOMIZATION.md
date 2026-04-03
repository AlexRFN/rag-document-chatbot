# Customization Guide

## Quick Start

### Option 1: Command Line

```bash
python embed.py --text-file my_book.pdf --db-path my_db
python query.py --db-path my_db
```

### Option 2: Edit config.py

```python
TEXT_FILE = SCRIPT_DIR / "my_book.pdf"
DB_PATH = SCRIPT_DIR / "my_db"
COLLECTION_NAME = "my_book"

SYSTEM_PROMPT = """You are a guide to [YOUR SUBJECT].

{history_context}Context: {context}

Question: {question}

Answer:"""
```

Then run:
```bash
python embed.py
python query.py
```

## Settings Reference

### Files
| Setting | Default | Description |
|---------|---------|-------------|
| `TEXT_FILE` | `source.txt` | Source file (.txt, .md, .pdf, .docx) |
| `DB_PATH` | `rag_db` | Database directory |
| `COLLECTION_NAME` | `documents` | Collection name |

### Chunking
| Setting | Default | Description |
|---------|---------|-------------|
| `CHUNK_SIZE` | 3000 | Characters per chunk |
| `OVERLAP_SIZE` | 200 | Overlap between chunks |
| `EMBEDDING_BATCH_SIZE` | 100 | Chunks per API call |

### Retrieval & Generation
| Setting | Default | Description |
|---------|---------|-------------|
| `N_RESULTS` | 15 | Chunks retrieved per query |
| `EMBEDDING_MODEL` | `text-embedding-004` | Embedding model |
| `GENERATION_MODEL` | `gemini-3-flash-preview` | Generation model |
| `CONVERSATION_HISTORY_LENGTH` | 3 | Q&A pairs to remember |

## Tuning Tips

**Better answers:** Increase `N_RESULTS` or `CHUNK_SIZE`

**Faster responses:** Decrease `N_RESULTS`

**Different subjects:** Customize `SYSTEM_PROMPT`

## System Prompt

Keep these placeholders:
- `{history_context}` — Previous conversation
- `{context}` — Retrieved chunks
- `{question}` — User's question

## Supported File Formats

The following formats are supported natively:

| Format | Extensions |
|--------|------------|
| Plain text | `.txt` |
| Markdown | `.md` |
| PDF | `.pdf` |
| Word | `.docx` |

## Command-Line Options

**embed.py:**
```
--text-file FILE     Source text
--db-path PATH       Database directory
--collection NAME    Collection name
--chunk-size SIZE    Chunk size (default: 3000)
--overlap SIZE       Overlap size (default: 200)
```

**query.py:**
```
--db-path PATH       Database directory
--collection NAME    Collection name
```
