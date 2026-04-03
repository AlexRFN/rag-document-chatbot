# RAG Q&A Chatbot

A RAG chatbot that answers questions about any document using Google's Generative AI and ChromaDB.

## Requirements

Python 3.10+

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API key**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your [Google API key](https://aistudio.google.com/apikey).

3. **Create the database** (first time only)
   ```bash
   python embed.py
   ```

## Usage

```bash
python query.py
```

## Use With Your Own Text

Supported formats: `.txt`, `.md`, `.pdf`, `.docx`

```bash
python embed.py --text-file my_book.pdf --db-path my_db
python query.py --db-path my_db
```

Or edit `config.py` for permanent changes. See [CUSTOMIZATION.md](CUSTOMIZATION.md) for details.

## Project Structure

```
embed.py        - Creates embeddings from text
query.py        - Interactive Q&A chatbot
config.py       - All settings
verify_db.py    - Database verification
rag_db/         - Vector database (generated)
```

## How It Works

1. `embed.py` splits text into chunks, embeds them with Google's API, stores in ChromaDB
2. `query.py` embeds your question, finds similar chunks, generates an answer with Gemini