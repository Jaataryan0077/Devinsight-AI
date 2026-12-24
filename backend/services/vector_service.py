# Handles ChromaDB so that the embedding service
# does not need to know about ChromaDB.
# This keeps the components modular.

import chromadb
import re
from dataclasses import dataclass

from backend.services.embedding_service import generate_embedding


# ==========================================
# CHROMADB CLIENT
# ==========================================

# Persistent storage:
# Data remains available after restarting FastAPI.

client = chromadb.PersistentClient(
    path="data/chroma"
)


# ==========================================
# CHROMADB COLLECTION
# ==========================================

collection = client.get_or_create_collection(
    name="devinsight_documents"
)


@dataclass
class RetrievedDocument:
    page_content: str
    metadata: dict


class LocalRetriever:
    def __init__(self, search_kwargs: dict):
        self.k = search_kwargs.get("k", 4)
        self.filter = search_kwargs.get("filter", {})

    def invoke(self, query: str) -> list[RetrievedDocument]:
        where = self.filter or None
        records = collection.get(
            where=where,
            include=["documents", "metadatas"],
        )
        query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
        ranked = []
        for index, text in enumerate(records.get("documents") or []):
            metadata = (records.get("metadatas") or [])[index] or {}
            content_terms = set(re.findall(r"[a-z0-9]+", text.lower()))
            overlap = len(query_terms & content_terms)
            ranked.append((overlap, index, text, metadata))

        ranked.sort(key=lambda item: (-item[0], item[1]))
        return [
            RetrievedDocument(page_content=text, metadata=metadata)
            for _, _, text, metadata in ranked[:self.k]
        ]


class LocalVectorStore:
    def as_retriever(self, search_kwargs: dict | None = None) -> LocalRetriever:
        return LocalRetriever(search_kwargs or {})


vector_store = LocalVectorStore()


# ==========================================
# ADD REQUIREMENTS TO CHROMADB
# ==========================================

def add_documents(
    requirements: list[dict],
    document_id: str
):

    existing = collection.get(
        where={"document_id": document_id},
        include=["metadatas"],
    )
    existing_ids = set(existing.get("ids", []))

    if not requirements:
        if existing_ids:
            collection.delete(ids=list(existing_ids))
        return

    ids = []
    documents = []
    embeddings_list = []
    metadatas = []

    for requirement in requirements:

        requirement_id = requirement[
            "requirement_id"
        ]

        requirement_number = requirement[
            "requirement_number"
        ]

        requirement_text = requirement[
            "requirement"
        ]

        # --------------------------------------
        # Unique Chroma document ID
        # --------------------------------------

        chunk_id = (
            f"{document_id}_{requirement_id}"
        )

        ids.append(chunk_id)

        # --------------------------------------
        # Actual requirement text
        # --------------------------------------

        documents.append(
            requirement_text
        )

        # --------------------------------------
        # Generate embedding
        # --------------------------------------

        embedding = generate_embedding(
            requirement_text
        )

        embeddings_list.append(
            embedding
        )

        # --------------------------------------
        # Metadata
        # --------------------------------------

        metadatas.append({

            "document_id":
                document_id,

            "requirement_id":
                requirement_id,

            "requirement_number":
                requirement_number,

            "category":
                requirement.get("category", "Other")
        })

    # ==========================================
    # STORE IN CHROMADB
    # ==========================================

    # Upsert keeps re-uploading the same document from failing on duplicate
    # Chroma IDs and refreshes changed requirement text in place.
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings_list,
        metadatas=metadatas
    )

    stale_ids = existing_ids.difference(ids)
    if stale_ids:
        collection.delete(ids=list(stale_ids))


# ==========================================
# SEARCH DOCUMENTS
# ==========================================

def search_documents(
    query: str,
    document_id: str,
    n_results: int = 3
):

    documents = vector_store.as_retriever({
        "k": n_results,
        "filter": {"document_id": document_id},
    }).invoke(query)

    return {
        "documents": [[document.page_content for document in documents]],
        "metadatas": [[document.metadata for document in documents]],
    }
