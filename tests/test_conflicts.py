from backend.services.vector_service import vector_store
from backend.services.requirement_service import extract_requirements
from backend.services.conflict_service import detect_conflicts


document_id = "YOUR_DOCUMENT_FILENAME.pdf"


# Retrieve document chunks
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


# Extract requirements
requirements = extract_requirements(context)

print("\n========== REQUIREMENTS ==========")

for requirement in requirements:
    print(
        requirement["requirement_id"],
        "→",
        requirement["requirement"]
    )


# Detect conflicts
conflicts = detect_conflicts(requirements)

print("\n========== CONFLICTS ==========")

if not conflicts:
    print("No conflicts detected.")

else:
    for conflict in conflicts:
        print("\n-----------------------------")
        print("Requirement 1:", conflict["requirement_1"])
        print("Requirement 2:", conflict["requirement_2"])
        print("Type:", conflict["conflict_type"])
        print("Severity:", conflict["severity"])
        print("Evidence:", conflict["evidence"])
        print("Explanation:", conflict["explanation"])
        print("Recommendation:", conflict["recommendation"])