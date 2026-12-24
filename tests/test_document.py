from backend.services.vector_service import vector_store


retriever = vector_store.as_retriever(
    search_kwargs={"k": 2}
)

query = "What does the document say about password reset?"

documents = retriever.invoke(query)

print("LangChain retriever working!")
print("Documents retrieved:", len(documents))

for i, document in enumerate(documents, start=1):
    print(f"\n--- Result {i} ---")
    print(document.page_content[:500])