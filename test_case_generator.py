
import json
import os
import re
from typing import List

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)


# --------------------------------------------------
# PYDANTIC MODELS
# --------------------------------------------------

class RequirementAnalysis(BaseModel):
    feature_summary: str
    identified_conditions: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    scenario_categories: List[str] = Field(
        default_factory=lambda: ["positive", "negative", "edge"]
    )
    is_clear: bool = True


class TestCase(BaseModel):
    title: str
    scenario_type: str
    preconditions: str
    steps: List[str]
    test_data: str
    expected_result: str
    priority: str


class TestCaseResponse(BaseModel):
    test_cases: List[TestCase]


# --------------------------------------------------
# LOCAL LLM
# --------------------------------------------------

def get_llm():
    """Create the local Ollama language model."""

    return ChatOllama(
        model=MODEL_NAME,
        base_url=OLLAMA_BASE_URL,
        temperature=0.2,
        format="json",
        num_predict=4096
    )


# --------------------------------------------------
# JSON HELPER
# --------------------------------------------------

def extract_json(response_text: str) -> dict:
    """Convert the LLM response into a Python dictionary."""

    if not response_text or not response_text.strip():
        raise ValueError("The AI model returned an empty response.")

    cleaned = response_text.strip()

    # Remove Markdown code fences if the model adds them.
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"The AI returned invalid JSON: {error}"
        ) from error

    if not isinstance(result, dict):
        raise ValueError("The AI response must be a JSON object.")

    return result


# --------------------------------------------------
# REQUIREMENT ANALYSIS
# --------------------------------------------------

def analyze_requirement(requirement: str) -> RequirementAnalysis:
    """
    Analyze a plain-English software requirement.

    Returns a validated RequirementAnalysis object.
    """

    if not requirement or not requirement.strip():
        raise ValueError("Please enter a software requirement.")

    prompt = """
You are an experienced software requirements analyst.

Analyze the software requirement below.

Return ONLY a valid JSON object with these exact fields:

{{
    "feature_summary": "A short summary of the feature",
    "identified_conditions": [
        "Conditions explicitly mentioned in the requirement"
    ],
    "missing_information": [
        "Details that are not specified or are unclear"
    ],
    "scenario_categories": [
        "positive",
        "negative",
        "edge"
    ],
    "is_clear": true
}}

Rules:
1. Use the exact field names shown above.
2. Do not invent application rules.
3. List only conditions supported by the requirement.
4. Mention unspecified details in missing_information.
5. Set is_clear to false if the feature itself cannot be understood.
6. Return JSON only. Do not include Markdown.

Software requirement:
{requirement}
""".format(requirement=requirement.strip())

    llm = get_llm()
    response = llm.invoke(prompt)

    data = extract_json(response.content)

    # Support a few older field names if the model returns them.
    if "feature_summary" not in data:
        data["feature_summary"] = (
            data.get("feature_name")
            or data.get("feature_description")
            or data.get("testing_purpose")
            or ""
        )

    if "identified_conditions" not in data:
        data["identified_conditions"] = data.get("assumptions", [])

    if "missing_information" not in data:
        data["missing_information"] = []

    if "scenario_categories" not in data:
        data["scenario_categories"] = [
            "positive",
            "negative",
            "edge"
        ]

    if "is_clear" not in data:
        data["is_clear"] = True

    return RequirementAnalysis.model_validate(data)


# --------------------------------------------------
# TEST CASE GENERATION
# --------------------------------------------------

def generate_test_cases(
    requirement: str,
    analysis: RequirementAnalysis
) -> List[dict]:
    """
    Generate and validate manual test cases.

    Returns a list of dictionaries suitable for Streamlit
    display, SQLite storage, and CSV export.
    """

    if not requirement or not requirement.strip():
        raise ValueError("Requirement cannot be empty.")

    if isinstance(analysis, RequirementAnalysis):
        analysis_data = analysis.model_dump()
    else:
        analysis_data = analysis

    prompt = """
You are an experienced manual software testing engineer.

Generate manual test cases using the software requirement and analysis.

Include:
- Positive scenarios
- Negative scenarios
- Edge scenarios

Return ONLY a valid JSON object in this exact structure:

{{
    "test_cases": [
        {{
            "title": "Clear test case title",
            "scenario_type": "positive",
            "preconditions": "Conditions required before testing",
            "steps": [
                "Step 1",
                "Step 2"
            ],
            "test_data": "Sample test data",
            "expected_result": "Expected application behavior",
            "priority": "High"
        }}
    ]
}}

Rules:
1. Use only positive, negative, or edge for scenario_type.
2. Use only High, Medium, or Low for priority.
3. Every test case must contain all seven fields.
4. Steps must be a list of strings.
5. Do not create duplicate test cases.
6. Do not invent application rules.
7. Clearly label assumptions when information is missing.
8. Return JSON only. Do not include Markdown.

Requirement analysis:
{analysis}

Original software requirement:
{requirement}
""".format(
        analysis=json.dumps(analysis_data, ensure_ascii=False),
        requirement=requirement.strip()
    )

    llm = get_llm()
    response = llm.invoke(prompt)

    data = extract_json(response.content)

    if "test_cases" not in data:
        raise ValueError(
            "AI response is missing the 'test_cases' field."
        )

    validated_response = TestCaseResponse.model_validate(data)

    final_cases = []

    for index, case in enumerate(
        validated_response.test_cases,
        start=1
    ):
        case_data = case.model_dump()

        # Normalize scenario type.
        scenario = case_data["scenario_type"].lower().strip()

        if scenario not in ["positive", "negative", "edge"]:
            scenario = "edge"

        case_data["scenario_type"] = scenario

        # Normalize priority.
        priority = case_data["priority"].capitalize()

        if priority not in ["High", "Medium", "Low"]:
            priority = "Medium"

        case_data["priority"] = priority

        # Add a unique ID for the application.
        case_data["test_case_id"] = f"TC-{index:03d}"

        final_cases.append(case_data)

    if not final_cases:
        raise ValueError("The AI did not generate any test cases.")

    return final_cases
