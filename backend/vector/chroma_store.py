"""ChromaDB vector store for document embeddings (RAG)."""

from __future__ import annotations

import logging
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

logger = logging.getLogger(__name__)

_chroma_client: chromadb.ClientAPI | None = None


def get_chroma_client() -> chromadb.ClientAPI:
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.Client(ChromaSettings(anonymized_telemetry=False))
    return _chroma_client


def get_or_create_collection(name: str = "research_docs"):
    client = get_chroma_client()
    return client.get_or_create_collection(name=name)


async def store_documents(
    texts: list[str],
    metadatas: list[dict[str, Any]],
    ids: list[str],
    collection_name: str = "research_docs",
) -> None:
    """Store document chunks in ChromaDB."""
    try:
        collection = get_or_create_collection(collection_name)
        collection.add(documents=texts, metadatas=metadatas, ids=ids)
    except Exception as exc:
        logger.error("ChromaDB store failed: %s", exc)


async def query_documents(
    query: str,
    n_results: int = 5,
    collection_name: str = "research_docs",
) -> list[dict[str, Any]]:
    """Query ChromaDB for relevant documents."""
    try:
        collection = get_or_create_collection(collection_name)
        results = collection.query(query_texts=[query], n_results=n_results)
        docs = []
        for i, doc in enumerate(results.get("documents", [[]])[0]):
            meta = (results.get("metadatas", [[]])[0][i] if results.get("metadatas") else {})
            docs.append({"content": doc, "metadata": meta})
        return docs
    except Exception as exc:
        logger.error("ChromaDB query failed: %s", exc)
        return []
