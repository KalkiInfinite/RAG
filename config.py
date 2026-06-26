"""Central settings for the RAG project. Tweak values here."""
import os
from pathlib import Path

# --- Folders ---
BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"      # drop your documents here
DB_DIR = BASE_DIR / "db"          # local vector database lives here (auto-created)

# --- Vector store ---
COLLECTION_NAME = "documents"

# --- Embeddings (local, runs on your machine) ---
# all-MiniLM-L6-v2 is small (~80MB) and fast. For higher quality, try
# "BAAI/bge-base-en-v1.5" (bigger, slower first download).
EMBEDDING_MODEL = os.environ.get("RAG_EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# --- Chunking (how documents are split for retrieval) ---
CHUNK_SIZE = 1000      # target characters per chunk
CHUNK_OVERLAP = 150    # characters shared between neighbouring chunks

# --- Retrieval ---
TOP_K = 5              # how many chunks to feed Claude per question

# --- Answer generation (Claude) ---
# Which Claude model writes the answers. Change it ANY TIME, three ways:
#   1. Edit the default below, or
#   2. Set RAG_CLAUDE_MODEL in your .env file, or
#   3. Prefix a single command, e.g.  RAG_CLAUDE_MODEL=claude-opus-4-8 python rag.py ask "..."
# The .env / environment value always wins over the default here.
#
# Common choices (cheapest+fastest first):
#   claude-haiku-4-5    - fastest, cheapest        ($1 / $5  per million tokens)
#   claude-sonnet-4-6   - balanced                 ($3 / $15 per million tokens)
#   claude-opus-4-8     - most capable             ($5 / $25 per million tokens)
#
# ⚠️ WHENEVER YOU CHANGE THIS MODEL, also set USE_THINKING below:
#       Haiku 4.5            -> USE_THINKING = False   (Haiku does NOT support it)
#       Sonnet 4.6 / Opus    -> True for best answers, False for speed/cost
CLAUDE_MODEL = os.environ.get("RAG_CLAUDE_MODEL", "claude-haiku-4-5")

# Extended "thinking" makes Claude reason before answering — better on hard
# questions, but slower and more expensive. Only supported on Opus 4.6+ and
# Sonnet 4.6 (NOT on Haiku 4.5). Keep this off for Haiku; turn it on if you
# switch to Opus/Sonnet and want maximum answer quality.
# >>> Remember: if you changed CLAUDE_MODEL above, toggle this to match. <<<
USE_THINKING = os.environ.get("RAG_USE_THINKING", "false").lower() == "true"

MAX_TOKENS = int(os.environ.get("RAG_MAX_TOKENS", "2048"))
