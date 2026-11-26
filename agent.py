
from test_case_generator import (
    analyze_requirement,
    generate_test_cases
)


def run_agent(requirement: str) -> dict:

    if not requirement or not requirement.strip():
        return {
            "success": False,
            "message": "Please enter a software requirement.",
            "analysis": None,
            "test_cases": []
        }

    try:
        # Analyze requirement
        analysis_object = analyze_requirement(requirement)

        # Convert Pydantic object into dictionary
        analysis = analysis_object.model_dump()

        # Check requirement clarity
        if not analysis["is_clear"]:
            return {
                "success": False,
                "message": "Requirement is unclear. Please provide more details.",
                "analysis": analysis,
                "test_cases": []
            }

        # Generate test cases
        test_cases = generate_test_cases(
            requirement,
            analysis_object
        )

        return {
            "success": True,
            "message": "Test cases generated successfully.",
            "analysis": analysis,
            "test_cases": test_cases
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Generation failed: {str(error)}",
            "analysis": None,
            "test_cases": []
        }
