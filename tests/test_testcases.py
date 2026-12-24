from backend.services.vector_service import vector_store
from backend.services.requirement_service import extract_requirements
from backend.services.testcase_service import generate_test_cases


document_id = "Untitled 4.pdf"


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


# Generate test cases
test_cases = generate_test_cases(requirements)

print("\n========== TEST CASES ==========")

for test_case in test_cases:
    print("\n-----------------------------")
    print("Test Case:", test_case["test_case_id"])
    print("Requirement:", test_case["requirement_id"])
    print("Description:", test_case["test_description"])
    print("Preconditions:", test_case["preconditions"])
    print("Priority:", test_case["priority"])

    print("Steps:")
    for index, step in enumerate(
        test_case["test_steps"],
        start=1
    ):
        print(f"{index}. {step}")

    print("Expected Result:")
    print(test_case["expected_result"])