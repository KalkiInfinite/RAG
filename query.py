"""Querying: retrieve relevant chunks and have Claude answer in natural language."""
import anthropic

import config
from store import get_collection

_client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

SYSTEM_PROMPT = (
    "You are a knowledgeable assistant that answers questions using the "
    "document excerpts provided as context. Answer naturally and "
    "conversationally, the way a helpful expert would in plain prose. "
    "Base your answer on the context; you may connect and synthesize across "
    "excerpts. If the context does not contain the answer, say so honestly "
    "rather than guessing. When useful, mention which source you drew from."
)


def retrieve(question, k=config.TOP_K):
    """Return the top-k (text, metadata) chunks most relevant to the question."""
    collection = get_collection()
    if collection.count() == 0:
        return []
    result = collection.query(query_texts=[question], n_results=k)
    docs = result["documents"][0]
    metas = result["metadatas"][0]
    return list(zip(docs, metas))


def _build_context(hits):
    return "\n\n---\n\n".join(
        f"[Source: {meta['source']}]\n{doc}" for doc, meta in hits
    )


def answer(question, stream=True):
    """Retrieve context and stream Claude's answer to stdout.

    Returns the list of source filenames used, so the caller can show them.
    """
    hits = retrieve(question)
    if not hits:
        print("No documents indexed yet. Run:  python rag.py ingest")
        return []

    user_message = (
        f"Context (document excerpts):\n\n{_build_context(hits)}\n\n"
        f"Question: {question}"
    )

    request = dict(
        model=config.CLAUDE_MODEL,
        max_tokens=config.MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    # Only enable thinking when configured (unsupported on Haiku 4.5).
    if config.USE_THINKING:
        request["thinking"] = {"type": "adaptive"}

    with _client.messages.stream(**request) as response:
        for text in response.text_stream:
            print(text, end="", flush=True)
    print()

    # De-duplicated source list, preserving order of relevance.
    sources = list(dict.fromkeys(meta["source"] for _, meta in hits))
    return sources
