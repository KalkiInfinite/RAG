# Local RAG over your documents

Drop documents of (almost) any type into `docs/`, index them once, then ask
questions in plain English. Search runs locally and for free; the final
natural-language answer is written by **Claude Opus 4.8**.

```
your documents ──► markitdown ──► chunks ──► local embeddings ──► ChromaDB
                                                                      │
question ─────────────────────────► search top matches ◄─────────────┘
                                                  │
                                         Claude Opus 4.8 ──► natural-language answer
```

## What you need
- Python 3.10+ (you have 3.13)
- An Anthropic API key — https://platform.claude.com → API keys
- Everything else installs with pip (vector DB + embeddings run locally)

## Setup (one time)

```bash
cd ~/RAG
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env        # then edit .env and paste your API key
```

> First run downloads the embedding model (~80 MB) and pulls in PyTorch via
> `sentence-transformers`, so the initial `pip install` is a few hundred MB.

## Use it

```bash
# 1. Put files in ./docs  (PDF, Word, PowerPoint, Excel, HTML, images, txt, md, …)

# 2. Index them
python rag.py ingest

# 3a. Ask one question
python rag.py ask "What does the contract say about termination?"

# 3b. Or chat interactively
python rag.py chat
```

Other commands:

```bash
python rag.py status     # how many chunks are indexed
python rag.py ingest path/to/file_or_folder   # index something outside ./docs
python rag.py reset      # wipe the index and start over
```

Re-running `ingest` updates changed files and adds new ones. Delete a file from
`docs/` and run `reset` + `ingest` to fully remove it.

## Changing the Claude model

Default is **Haiku 4.5** (fast + cheap). Change it any time, three ways:

```bash
# A) edit config.py            -> CLAUDE_MODEL = "claude-sonnet-4-6"
# B) set it in .env            -> RAG_CLAUDE_MODEL=claude-opus-4-8
# C) override one command      -> RAG_CLAUDE_MODEL=claude-opus-4-8 python rag.py ask "..."
```

| Model | Speed/Cost | Use when |
|---|---|---|
| `claude-haiku-4-5` | fastest, cheapest | quick lookups, high volume (default) |
| `claude-sonnet-4-6` | balanced | most everyday Q&A |
| `claude-opus-4-8` | most capable | hard, nuanced questions |

For Opus/Sonnet you can also set `RAG_USE_THINKING=true` for deeper reasoning
(leave it off for Haiku — Haiku 4.5 doesn't support it).

## Other tuning (in `config.py`)
- `EMBEDDING_MODEL` — swap to `BAAI/bge-base-en-v1.5` for better retrieval quality
- `CHUNK_SIZE` / `CHUNK_OVERLAP` — how documents are split
- `TOP_K` — how many chunks Claude sees per question (more context vs. more cost)
- `MAX_TOKENS` — answer length cap

## Files
| File | Role |
|------|------|
| `config.py` | all settings in one place |
| `ingest.py` | read any file → chunk → store |
| `store.py` | the local ChromaDB collection + embeddings |
| `query.py` | retrieve chunks → Claude writes the answer |
| `rag.py` | the command-line interface |
```
