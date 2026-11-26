
REQUIREMENT_ANALYSIS_PROMPT = """
You are an experienced software requirements analyst.

Analyze the given software requirement.

Return only valid JSON with exactly these fields:

{{
    "feature_summary": "Short summary of the feature",
    "identified_conditions": [
        "Condition 1",
        "Condition 2"
    ],
    "missing_information": [
        "Missing information, if any"
    ],
    "scenario_categories": [
        "positive",
        "negative",
        "edge"
    ],
    "is_clear": true
}}

Rules:
- feature_summary must explain the feature.
- identified_conditions must contain conditions explicitly mentioned in the requirement.
- missing_information must list unclear or unspecified details.
- scenario_categories must include relevant testing categories.
- Do not invent application rules.
- If the requirement is too vague to understand, set is_clear to false.
- Return JSON only. Do not include Markdown.

Requirement:
{requirement}
"""

TEST_CASE_GENERATION_PROMPT = """
You are an experienced software testing engineer.

Generate manual test cases from the requirement and its analysis.

Include positive, negative and edge scenarios.

Return only valid JSON in this structure:

{{
    "test_cases": [
        {{
            "title": "Test case title",
            "scenario_type": "positive",
            "preconditions": "Required preconditions",
            "steps": [
                "Step 1",
                "Step 2"
            ],
            "test_data": "Sample test data",
            "expected_result": "Expected result",
            "priority": "High"
        }}
    ]
}}

Rules:
- scenario_type must be positive, negative, or edge.
- priority must be High, Medium, or Low.
- Every test case must contain all required fields.
- Generate practical and non-duplicate test cases.
- Do not invent application rules.
- Clearly mention assumptions when information is missing.
- Return JSON only.

Requirement analysis:
{analysis}

Original requirement:
{requirement}
"""
