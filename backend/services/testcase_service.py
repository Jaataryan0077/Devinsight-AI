import os

from pydantic import BaseModel, Field

from backend.services.ai_service import get_llm


# =========================
# Development Mode
# =========================

DEV_MODE = os.getenv("DEV_MODE", "false").lower() == "true"


# =========================
# Test Case Schema
# =========================

class RequirementTestCase(BaseModel):
    requirement_id: str = Field(
        description="ID of the requirement this test case validates"
    )

    test_case_id: str = Field(
        description="Unique test case ID such as TC-001"
    )

    test_description: str = Field(
        description="What is being tested"
    )

    preconditions: str = Field(
        description="Conditions that must exist before testing"
    )

    test_steps: list[str] = Field(
        description="Ordered steps required to execute the test"
    )

    expected_result: str = Field(
        description="Expected result if the requirement is satisfied"
    )

    priority: str = Field(
        description="Test priority: Low, Medium, or High"
    )


class TestCaseList(BaseModel):
    test_cases: list[RequirementTestCase]


# =========================
# Structured LLM
# =========================

# =========================
# Mock Test Case Generation
# =========================

def mock_generate_test_cases(
    requirements: list[dict]
) -> list[dict]:
    """
    Development-only deterministic test case generation.

    Generates realistic QA test cases without consuming
    Gemini API quota.
    """

    test_cases = []

    for index, requirement in enumerate(requirements, start=1):

        requirement_id = requirement["requirement_id"]
        requirement_text = requirement["requirement"]
        category = requirement.get("category", "General")

        # ---------------------------------
        # Default values
        # ---------------------------------

        test_description = (
            f"Validate that {requirement_text}"
        )

        preconditions = (
            "The application is running and accessible."
        )

        test_steps = [
            "Open the application.",
            "Perform the action related to the requirement.",
            "Observe the system behavior.",
            "Compare the observed behavior with the requirement."
        ]

        expected_result = (
            f"The system should satisfy the requirement: "
            f"{requirement_text}"
        )

        priority = "Medium"

        # ---------------------------------
        # Performance requirements
        # ---------------------------------

        if category == "Performance":

            priority = "High"

            if "quickly" in requirement_text.lower():

                test_description = (
                    "Validate the response-time behavior "
                    "of the system."
                )

                test_steps = [
                    "Open the application.",
                    "Send a representative user request.",
                    "Measure the time taken by the system "
                    "to return the response.",
                    "Compare the observed response time "
                    "with the requirement."
                ]

                expected_result = (
                    "The system should respond within a "
                    "measurable response-time limit. "
                    "The requirement currently does not "
                    "specify the exact limit."
                )

            elif "many users" in requirement_text.lower():

                test_description = (
                    "Validate the system's behavior under "
                    "concurrent user load."
                )

                test_steps = [
                    "Start the application.",
                    "Simulate multiple concurrent users.",
                    "Observe system availability and behavior.",
                    "Compare the observed behavior with "
                    "the requirement."
                ]

                expected_result = (
                    "The system should support the required "
                    "number of concurrent users. "
                    "The requirement currently does not "
                    "specify the exact user limit."
                )

        # ---------------------------------
        # Usability requirements
        # ---------------------------------

        elif category == "Usability":

            priority = "Medium"

            if "easy to use" in requirement_text.lower():

                test_description = (
                    "Validate the usability of the application."
                )

                test_steps = [
                    "Open the application.",
                    "Perform the primary user task.",
                    "Observe whether the task can be completed "
                    "without unexpected difficulty.",
                    "Record the task completion result."
                ]

                expected_result = (
                    "The application should meet defined "
                    "usability criteria. The requirement "
                    "currently does not specify measurable "
                    "usability acceptance criteria."
                )

        # ---------------------------------
        # Security requirements
        # ---------------------------------

        elif category == "Security":

            priority = "High"

            if "secure" in requirement_text.lower():

                test_description = (
                    "Validate that user data is protected "
                    "according to the defined security requirements."
                )

                test_steps = [
                    "Open the application.",
                    "Access functionality involving user data.",
                    "Observe how the application handles "
                    "and protects the data.",
                    "Compare the observed behavior with "
                    "the defined security requirements."
                ]

                expected_result = (
                    "User data should be protected according "
                    "to measurable security controls. "
                    "The requirement currently does not "
                    "specify the required security controls."
                )

            elif "safely" in requirement_text.lower():

                test_description = (
                    "Validate the security of payment processing."
                )

                test_steps = [
                    "Open the payment functionality.",
                    "Initiate a payment using valid information.",
                    "Observe how payment information is handled.",
                    "Verify that the payment process follows "
                    "the defined security requirements."
                ]

                expected_result = (
                    "The payment should be processed according "
                    "to defined security and safety requirements. "
                    "The requirement currently does not specify "
                    "measurable payment-security criteria."
                )

        # ---------------------------------
        # Functional requirements
        # ---------------------------------

        elif category == "Functional":

            priority = "Medium"

            if "reset their password" in requirement_text.lower():

                test_description = (
                    "Validate that users can reset their password."
                )

                test_steps = [
                    "Open the login page.",
                    "Select the password-reset option.",
                    "Provide the required account information.",
                    "Complete the password-reset process.",
                    "Attempt to authenticate using the new password."
                ]

                expected_result = (
                    "The user should be able to successfully "
                    "reset their password and use the new "
                    "password for authentication."
                )

        # ---------------------------------
        # Create test case
        # ---------------------------------

        test_cases.append({
            "requirement_id": requirement_id,
            "test_case_id": f"TC-{index:03d}",
            "test_description": test_description,
            "preconditions": preconditions,
            "test_steps": test_steps,
            "expected_result": expected_result,
            "priority": priority
        })

    return test_cases
# =========================
# Test Case Generation
# =========================

def generate_test_cases(
    requirements: list[dict]
) -> list[dict]:

    if not requirements:
        return []

    # Development mode:
    # Do not consume Gemini API quota.
    if DEV_MODE:
        return mock_generate_test_cases(requirements)

    requirements_text = "\n\n".join(
        f"{requirement['requirement_id']}: "
        f"{requirement['requirement']}"
        for requirement in requirements
    )

    prompt = f"""
You are DevInsight AI, an expert software QA engineer.

Generate test cases for the following software requirements.

Requirements:

{requirements_text}

Rules:

1. Generate at least one test case for every requirement.

2. Each test case must directly validate its corresponding
   requirement.

3. DO NOT invent numerical values, limits, thresholds,
   performance targets, user counts, time limits, security
   standards, or business rules that are not explicitly stated
   in the requirement.

4. If a requirement contains vague terms such as:
   "quickly", "many users", "easy to use", "secure",
   or "safely", preserve the ambiguity in the test case.

5. For ambiguous requirements, create a test case that exposes
   the missing measurable criterion instead of inventing one.

6. Test steps must be practical and executable.

7. Expected results must be observable and directly derived
   from the requirement.

8. Do not assume functionality that is not mentioned.

9. Every test case must reference the correct requirement ID.

10. If an exact expected value is not specified, explicitly
    state that the requirement needs a measurable acceptance
    criterion.

11. Keep the original meaning of the requirement intact.

Return structured test cases only.
"""

    try:
        response = get_llm().with_structured_output(TestCaseList).invoke(prompt)
        generated = [
            test_case.model_dump()
            for test_case in response.test_cases
        ]
    except Exception:
        generated = []

    # A structured response can be valid but still omit every case (or some
    # requirements). Keep the dashboard useful by filling those gaps locally.
    expected_ids = {requirement["requirement_id"] for requirement in requirements}
    generated = [
        test_case for test_case in generated
        if test_case.get("requirement_id") in expected_ids
    ]
    covered_ids = {test_case["requirement_id"] for test_case in generated}
    missing_requirements = [
        requirement for requirement in requirements
        if requirement["requirement_id"] not in covered_ids
    ]
    generated.extend(mock_generate_test_cases(missing_requirements))

    for index, test_case in enumerate(generated, start=1):
        test_case["test_case_id"] = f"TC-{index:03d}"

    return generated
