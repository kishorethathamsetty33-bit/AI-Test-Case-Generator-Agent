
import sqlite3
import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from agent import run_agent


# ==========================================================
# APPLICATION CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AI Test Case Generator Agent",
    page_icon="🧪",
    layout="wide"
)

DB_PATH = Path(__file__).parent / "app_history.db"


# ==========================================================
# DATABASE FUNCTIONS
# ==========================================================

def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    """Create database tables if they do not already exist."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS generations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requirement TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS test_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generation_id INTEGER NOT NULL,
                test_case_id TEXT,
                title TEXT NOT NULL,
                scenario_type TEXT NOT NULL,
                preconditions TEXT,
                steps TEXT,
                test_data TEXT,
                expected_result TEXT,
                priority TEXT,
                FOREIGN KEY (generation_id)
                    REFERENCES generations(id)
                    ON DELETE CASCADE
            )
        """)

        connection.commit()


def save_generation(requirement, test_cases):
    """Save a requirement and its test cases."""

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO generations (requirement, created_at)
            VALUES (?, ?)
            """,
            (
                requirement,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        )

        generation_id = cursor.lastrowid

        for case in test_cases:
            cursor.execute(
                """
                INSERT INTO test_cases (
                    generation_id,
                    test_case_id,
                    title,
                    scenario_type,
                    preconditions,
                    steps,
                    test_data,
                    expected_result,
                    priority
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    generation_id,
                    case.get("test_case_id", ""),
                    case.get("title", ""),
                    case.get("scenario_type", ""),
                    case.get("preconditions", ""),
                    json.dumps(case.get("steps", [])),
                    case.get("test_data", ""),
                    case.get("expected_result", ""),
                    case.get("priority", "Medium")
                )
            )

        connection.commit()

    return generation_id


def get_history():
    """Return all saved generations."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT id, requirement, created_at
            FROM generations
            ORDER BY id DESC
        """).fetchall()

    return rows


def get_saved_test_cases(generation_id):
    """Load test cases for one saved generation."""

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                id,
                test_case_id,
                title,
                scenario_type,
                preconditions,
                steps,
                test_data,
                expected_result,
                priority
            FROM test_cases
            WHERE generation_id = ?
            ORDER BY id
            """,
            (generation_id,)
        ).fetchall()

    cases = []

    for row in rows:

        try:
            steps = json.loads(row[5]) if row[5] else []
        except (json.JSONDecodeError, TypeError):
            steps = [str(row[5])] if row[5] else []

        cases.append({
            "db_id": row[0],
            "test_case_id": row[1],
            "title": row[2],
            "scenario_type": row[3],
            "preconditions": row[4],
            "steps": steps,
            "test_data": row[6],
            "expected_result": row[7],
            "priority": row[8]
        })

    return cases


def update_saved_test_case(case):
    """Update an edited test case in SQLite."""

    with get_connection() as connection:

        connection.execute(
            """
            UPDATE test_cases
            SET
                title = ?,
                scenario_type = ?,
                preconditions = ?,
                steps = ?,
                test_data = ?,
                expected_result = ?,
                priority = ?
            WHERE id = ?
            """,
            (
                case["title"],
                case["scenario_type"],
                case["preconditions"],
                json.dumps(case["steps"]),
                case["test_data"],
                case["expected_result"],
                case["priority"],
                case["db_id"]
            )
        )

        connection.commit()


def delete_saved_test_case(db_id):
    """Delete a test case from SQLite."""

    with get_connection() as connection:

        connection.execute(
            "DELETE FROM test_cases WHERE id = ?",
            (db_id,)
        )

        connection.commit()


def delete_saved_generation(generation_id):
    """Delete a generation and all its test cases."""

    with get_connection() as connection:

        connection.execute(
            "DELETE FROM test_cases WHERE generation_id = ?",
            (generation_id,)
        )

        connection.execute(
            "DELETE FROM generations WHERE id = ?",
            (generation_id,)
        )

        connection.commit()


# Initialize database
initialize_database()


# ==========================================================
# SESSION STATE
# ==========================================================

if "requirement" not in st.session_state:
    st.session_state.requirement = ""

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "test_cases" not in st.session_state:
    st.session_state.test_cases = []

if "generation_id" not in st.session_state:
    st.session_state.generation_id = None

if "generation_message" not in st.session_state:
    st.session_state.generation_message = ""


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def steps_to_text(steps):
    if isinstance(steps, list):
        return "\n".join(str(step) for step in steps)

    return str(steps or "")


def steps_to_list(steps_text):
    return [
        line.strip()
        for line in steps_text.splitlines()
        if line.strip()
    ]


def export_test_cases(cases):
    """Convert test cases into CSV data."""

    export_rows = []

    for case in cases:
        export_rows.append({
            "Test Case ID": case.get("test_case_id", ""),
            "Title": case.get("title", ""),
            "Scenario Type": case.get("scenario_type", ""),
            "Preconditions": case.get("preconditions", ""),
            "Steps": steps_to_text(case.get("steps", [])),
            "Test Data": case.get("test_data", ""),
            "Expected Result": case.get("expected_result", ""),
            "Priority": case.get("priority", "")
        })

    dataframe = pd.DataFrame(export_rows)

    return dataframe.to_csv(index=False).encode("utf-8-sig")


def save_current_case_changes():
    """Persist all current cases that have database IDs."""

    for case in st.session_state.test_cases:
        if case.get("db_id") is not None:
            update_saved_test_case(case)


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.title("🧪 AI Test Case Generator")

page = st.sidebar.radio(
    "Navigation",
    [
        "Generate Test Cases",
        "Saved History",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Powered by Local AI")
st.sidebar.caption("Ollama + LangChain + Streamlit + SQLite")


# ==========================================================
# PAGE 1: GENERATE TEST CASES
# ==========================================================

if page == "Generate Test Cases":

    st.title("🧪 AI Test Case Generator Agent")

    st.write(
        "Convert software requirements into structured "
        "manual test cases using Local AI."
    )

    st.divider()

    st.subheader("Requirement Input")

    st.write(
        "Describe the feature clearly to generate relevant "
        "positive, negative and edge scenarios."
    )

    requirement_input = st.text_area(
        "Enter your software requirement",
        value=st.session_state.requirement,
        height=150,
        placeholder=(
            "Example: A registered user should be able to log in "
            "using an email address and password."
        )
    )

    if st.button(
        "🚀 Generate Test Cases",
        type="primary",
        use_container_width=True
    ):

        if not requirement_input.strip():

            st.error("Please enter a software requirement.")

        else:

            with st.spinner(
                "Local AI is analyzing your requirement "
                "and generating test cases..."
            ):

                result = run_agent(requirement_input.strip())

            if result.get("success"):

                analysis = result.get("analysis")
                cases = result.get("test_cases", [])

                if not isinstance(analysis, dict):
                    st.error("Invalid requirement analysis returned by the agent.")

                elif not isinstance(cases, list) or not cases:
                    st.error("The AI did not return valid test cases.")

                else:

                    # Save generation and test cases to SQLite.
                    try:
                        generation_id = save_generation(
                            requirement_input.strip(),
                            cases
                        )

                        # Load database IDs for editing and deleting.
                        saved_cases = get_saved_test_cases(generation_id)

                        st.session_state.requirement = requirement_input.strip()
                        st.session_state.analysis = analysis
                        st.session_state.test_cases = saved_cases
                        st.session_state.generation_id = generation_id
                        st.session_state.generation_message = (
                            "Test cases generated and saved successfully."
                        )

                        st.success(
                            st.session_state.generation_message
                        )

                    except Exception as error:
                        st.error(
                            f"Database saving failed: {error}"
                        )

            else:

                st.error(
                    result.get(
                        "message",
                        "Test case generation failed."
                    )
                )

    # ------------------------------------------------------
    # REQUIREMENT ANALYSIS
    # ------------------------------------------------------

    if st.session_state.analysis:

        analysis = st.session_state.analysis

        st.divider()
        st.subheader("📋 Requirement Analysis")

        st.write(
            "**Feature Summary:**",
            analysis.get("feature_summary", "Not available")
        )

        st.write("**Identified Conditions:**")

        conditions = analysis.get("identified_conditions", [])

        if conditions:
            for condition in conditions:
                st.write(f"- {condition}")
        else:
            st.write("No conditions identified.")

        st.write("**Missing Information:**")

        missing = analysis.get("missing_information", [])

        if missing:
            for item in missing:
                st.write(f"- {item}")
        else:
            st.write("No missing information reported.")

        st.write(
            "**Scenario Categories:**",
            ", ".join(analysis.get("scenario_categories", []))
        )

    # ------------------------------------------------------
    # GENERATED TEST CASES
    # ------------------------------------------------------

    if st.session_state.test_cases:

        st.divider()
        st.subheader("🧪 Generated Test Cases")

        cases = st.session_state.test_cases

        total = len(cases)

        positive_count = sum(
            1 for case in cases
            if case.get("scenario_type") == "positive"
        )

        negative_count = sum(
            1 for case in cases
            if case.get("scenario_type") == "negative"
        )

        edge_count = sum(
            1 for case in cases
            if case.get("scenario_type") == "edge"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Test Cases", total)
        col2.metric("Positive", positive_count)
        col3.metric("Negative", negative_count)
        col4.metric("Edge", edge_count)

        st.divider()

        # ----------------------------------------------
        # EDIT AND DELETE
        # ----------------------------------------------

        for index, case in enumerate(
            st.session_state.test_cases
        ):

            case_id = case.get(
                "test_case_id",
                f"TC-{index + 1:03d}"
            )

            with st.expander(
                f"{case_id} - {case.get('title', 'Test Case')}",
                expanded=False
            ):

                with st.form(
                    key=f"edit_form_{case.get('db_id', case_id)}"
                ):

                    title = st.text_input(
                        "Test Case Title",
                        value=case.get("title", "")
                    )

                    scenario_type = st.selectbox(
                        "Scenario Type",
                        ["positive", "negative", "edge"],
                        index=(
                            ["positive", "negative", "edge"].index(
                                case.get("scenario_type", "positive")
                            )
                            if case.get("scenario_type")
                            in ["positive", "negative", "edge"]
                            else 0
                        )
                    )

                    preconditions = st.text_area(
                        "Preconditions",
                        value=case.get("preconditions", "")
                    )

                    steps_text = st.text_area(
                        "Test Steps (one step per line)",
                        value=steps_to_text(case.get("steps", []))
                    )

                    test_data = st.text_area(
                        "Test Data",
                        value=case.get("test_data", "")
                    )

                    expected_result = st.text_area(
                        "Expected Result",
                        value=case.get("expected_result", "")
                    )

                    priority = st.selectbox(
                        "Priority",
                        ["High", "Medium", "Low"],
                        index=(
                            ["High", "Medium", "Low"].index(
                                case.get("priority", "Medium")
                            )
                            if case.get("priority")
                            in ["High", "Medium", "Low"]
                            else 1
                        )
                    )

                    update_button = st.form_submit_button(
                        "💾 Update Test Case"
                    )

                    if update_button:

                        if not title.strip():
                            st.error("Test case title cannot be empty.")

                        elif not steps_to_list(steps_text):
                            st.error("Please enter at least one test step.")

                        else:

                            updated_case = {
                                **case,
                                "title": title.strip(),
                                "scenario_type": scenario_type,
                                "preconditions": preconditions.strip(),
                                "steps": steps_to_list(steps_text),
                                "test_data": test_data.strip(),
                                "expected_result": expected_result.strip(),
                                "priority": priority
                            }

                            st.session_state.test_cases[index] = updated_case

                            try:
                                if updated_case.get("db_id") is not None:
                                    update_saved_test_case(updated_case)

                                st.success("Test case updated successfully.")
                                st.rerun()

                            except Exception as error:
                                st.error(f"Update failed: {error}")

                if st.button(
                    f"🗑️ Delete {case_id}",
                    key=f"delete_{case.get('db_id', case_id)}"
                ):

                    try:
                        db_id = case.get("db_id")

                        if db_id is not None:
                            delete_saved_test_case(db_id)

                        st.session_state.test_cases.pop(index)

                        st.success("Test case deleted.")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Delete failed: {error}")

        # ----------------------------------------------
        # CSV EXPORT
        # ----------------------------------------------

        st.divider()
        st.subheader("📥 Export Test Cases")

        csv_data = export_test_cases(
            st.session_state.test_cases
        )

        st.download_button(
            label="⬇️ Download Test Cases as CSV",
            data=csv_data,
            file_name="AI_Generated_Test_Cases.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.info(
            "Review generated test cases before using them "
            "for actual software testing."
        )


# ==========================================================
# PAGE 2: SAVED HISTORY
# ==========================================================

elif page == "Saved History":

    st.title("📚 Saved Test Case History")

    st.write(
        "View previously generated requirements and their test cases."
    )

    history = get_history()

    if not history:

        st.info("No saved history available. Generate test cases first.")

    else:

        st.write(f"Total saved generations: **{len(history)}**")

        history_options = {
            (
                f"Generation #{row[0]} | "
                f"{row[2]} | "
                f"{row[1][:65]}"
            ): row[0]
            for row in history
        }

        selected_label = st.selectbox(
            "Select a saved generation",
            list(history_options.keys())
        )

        selected_id = history_options[selected_label]

        selected_record = next(
            row for row in history
            if row[0] == selected_id
        )

        st.subheader("Original Requirement")
        st.write(selected_record[1])

        st.caption(
            f"Created at: {selected_record[2]}"
        )

        saved_cases = get_saved_test_cases(selected_id)

        st.subheader(
            f"Saved Test Cases ({len(saved_cases)})"
        )

        if saved_cases:

            display_rows = []

            for case in saved_cases:
                display_rows.append({
                    "Test Case ID": case["test_case_id"],
                    "Title": case["title"],
                    "Scenario Type": case["scenario_type"],
                    "Preconditions": case["preconditions"],
                    "Steps": steps_to_text(case["steps"]),
                    "Test Data": case["test_data"],
                    "Expected Result": case["expected_result"],
                    "Priority": case["priority"]
                })

            st.dataframe(
                pd.DataFrame(display_rows),
                use_container_width=True,
                hide_index=True
            )

            csv_data = export_test_cases(saved_cases)

            st.download_button(
                "⬇️ Download This Generation as CSV",
                data=csv_data,
                file_name=f"Test_Cases_Generation_{selected_id}.csv",
                mime="text/csv"
            )

        else:

            st.warning("This generation has no saved test cases.")

        st.divider()

        if st.button(
            "🗑️ Delete This Saved Generation",
            type="secondary"
        ):

            delete_saved_generation(selected_id)

            st.success("Saved generation deleted successfully.")

            st.rerun()


# ==========================================================
# PAGE 3: ABOUT PROJECT
# ==========================================================

elif page == "About Project":

    st.title("ℹ️ About AI Test Case Generator Agent")

    st.write("""
    **AI Test Case Generator Agent** is a local AI-powered
    software testing assistant.

    It converts plain-English software requirements into
    structured manual test cases.
    """)

    st.subheader("Project Objectives")

    st.markdown("""
    - Understand software requirements.
    - Identify feature conditions and missing information.
    - Generate positive test scenarios.
    - Generate negative test scenarios.
    - Generate edge test scenarios.
    - Assign test case priorities.
    - Allow editing and deleting test cases.
    - Store generation history using SQLite.
    - Export test cases into CSV format.
    """)

    st.subheader("Technology Stack")

    st.markdown("""
    | Technology | Purpose |
    |---|---|
    | Python | Application logic |
    | Ollama | Run local language model |
    | Llama 3.1 | Requirement analysis and generation |
    | LangChain | LLM integration |
    | Streamlit | User interface |
    | Pydantic | Output validation |
    | SQLite | Store test cases and history |
    | Pandas | CSV export |
    """)

    st.subheader("Workflow")

    st.markdown("""
    1. User enters a software requirement.
    2. Local LLM analyzes the requirement.
    3. Python validates the analysis output.
    4. The agent generates test cases.
    5. Pydantic validates the generated test cases.
    6. Test cases are stored in SQLite.
    7. User can edit, delete, view history, and export CSV.
    """)

    st.warning(
        "AI-generated test cases should be reviewed by a human "
        "before being used in actual software testing."
    )

    st.divider()

    st.caption("AI Test Case Generator Agent | Xpert Champs Internship Project")
