"""Vector store access — a single ChromaDB collection on local disk."""
import chromadb
from chromadb.utils import embedding_functions

import config

# Built once and reused. The embedding function turns text into vectors using a
# local sentence-transformers model, both when adding docs and when querying —
# using the same model on both sides is what makes search work.
_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=config.EMBEDDING_MODEL
)


def get_collection():
    """Return the persistent collection, creating it if needed."""
    client = chromadb.PersistentClient(path=str(config.DB_DIR))
    return client.get_or_create_collection(
        name=config.COLLECTION_NAME,
        embedding_function=_embedding_fn,
        metadata={"hnsw:space": "cosine"},
    )
