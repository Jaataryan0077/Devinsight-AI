from backend.services.ai_service import analyze_requirement


question = "What are the ambiguous requirements in the document?"

document_id ="Untitled 4.pdf"


result = analyze_requirement(
    question,
    document_id
)


print("\n========== QUESTION ==========")
print(result["question"])


print("\n========== ANALYSIS ==========")

for issue in result["analysis"]["issues"]:
    print("\n-----------------------------")
    print("Issue:", issue["issue"])
    print("Severity:", issue["severity"])
    print("Evidence:", issue["evidence"])
    print("Explanation:", issue["explanation"])
    print("Recommendation:", issue["recommendation"])


print("\n========== QUALITY SCORE ==========")
print(result["quality_score"])


print("\n========== SOURCES ==========")

for source in result["sources"]:
    print("\n-----------------------------")
    print(source)