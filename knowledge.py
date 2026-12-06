"""Thin wrappers around the RAG pipeline for older call sites."""

from rag import cite, rebuild, retrieve, stored_chunks


def load_chunks():
    return stored_chunks()


__all__ = ["load_chunks", "retrieve", "cite", "rebuild"]
