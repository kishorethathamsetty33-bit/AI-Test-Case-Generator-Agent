import pandas as pd


def generate_csv(test_cases):
    """
    Convert test cases into CSV format.
    """

    if not test_cases:
        raise ValueError(
            "No test cases available for export."
        )

    export_data = []

    for case in test_cases:

        export_data.append({

            "Test Case ID": case["test_case_id"],

            "Title": case["title"],

            "Scenario Type": case["scenario_type"],

            "Preconditions": case["preconditions"],

            "Test Steps": "\n".join(
                case["steps"]
            ),

            "Test Data": case["test_data"],

            "Expected Result": case["expected_result"],

            "Priority": case["priority"],

            "Assumptions": "; ".join(
                case.get("assumptions", [])
            )
        })

    dataframe = pd.DataFrame(export_data)

    return dataframe.to_csv(
        index=False
    ).encode("utf-8-sig")