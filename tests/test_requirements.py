from backend.services.vector_service import vector_store
from backend.services.requirement_service import extract_requirements


document_id = "Untitled 4.pdf"


retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 10,
        "filter": {
            "document_id": document_id
        }
    }
)

documents = retriever.invoke(
    "Extract all software requirements from this document."
)

context = "\n\n".join(
    document.page_content
    for document in documents
)

requirements = extract_requirements(context)


for requirement in requirements:
    print("\n-----------------------------")
    print("ID:", requirement["requirement_id"])
    print("Category:", requirement["category"])
    print("Requirement:", requirement["requirement"])