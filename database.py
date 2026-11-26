import sqlite3
import json
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "test_cases.db"


def get_connection():
    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """
    Create database tables automatically.
    """

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS requirements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requirement TEXT NOT NULL,
                analysis TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS test_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requirement_id INTEGER NOT NULL,
                test_case_id TEXT NOT NULL,
                title TEXT NOT NULL,
                scenario_type TEXT NOT NULL,
                preconditions TEXT NOT NULL,
                steps TEXT NOT NULL,
                test_data TEXT NOT NULL,
                expected_result TEXT NOT NULL,
                priority TEXT NOT NULL,
                assumptions TEXT NOT NULL,

                FOREIGN KEY (requirement_id)
                REFERENCES requirements(id)
                ON DELETE CASCADE
            )
        """)


def save_generation(requirement, analysis, test_cases):
    """
    Save requirement and all generated test cases
    in a single database transaction.
    """

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO requirements (requirement, analysis)
            VALUES (?, ?)
            """,
            (
                requirement,
                json.dumps(analysis, ensure_ascii=False)
            )
        )

        requirement_id = cursor.lastrowid

        for case in test_cases:

            connection.execute(
                """
                INSERT INTO test_cases (
                    requirement_id,
                    test_case_id,
                    title,
                    scenario_type,
                    preconditions,
                    steps,
                    test_data,
                    expected_result,
                    priority,
                    assumptions
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    requirement_id,
                    case["test_case_id"],
                    case["title"],
                    case["scenario_type"],
                    case["preconditions"],
                    json.dumps(case["steps"], ensure_ascii=False),
                    case["test_data"],
                    case["expected_result"],
                    case["priority"],
                    json.dumps(
                        case.get("assumptions", []),
                        ensure_ascii=False
                    )
                )
            )

        return requirement_id


def get_history():
    """
    Retrieve all previously saved requirements.
    """

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                r.id,
                r.requirement,
                r.created_at,
                COUNT(t.id) AS total_test_cases

            FROM requirements r

            LEFT JOIN test_cases t
            ON r.id = t.requirement_id

            GROUP BY r.id

            ORDER BY r.id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def get_test_cases(requirement_id):
    """
    Retrieve test cases for a selected requirement.
    """

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM test_cases
            WHERE requirement_id = ?
            ORDER BY id ASC
            """,
            (requirement_id,)
        ).fetchall()

        results = []

        for row in rows:

            case = dict(row)

            case["steps"] = json.loads(
                case["steps"]
            )

            case["assumptions"] = json.loads(
                case["assumptions"]
            )

            results.append(case)

        return results


def get_requirement(requirement_id):
    """
    Retrieve a previously saved requirement.
    """

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT *
            FROM requirements
            WHERE id = ?
            """,
            (requirement_id,)
        ).fetchone()

        if row is None:
            return None

        result = dict(row)

        result["analysis"] = json.loads(
            result["analysis"]
        )

        return result


def update_test_case(case_id, case_data):
    """
    Update an existing test case.
    """

    with get_connection() as connection:

        cursor = connection.execute(
            """
            UPDATE test_cases

            SET
                test_case_id = ?,
                title = ?,
                scenario_type = ?,
                preconditions = ?,
                steps = ?,
                test_data = ?,
                expected_result = ?,
                priority = ?,
                assumptions = ?

            WHERE id = ?
            """,
            (
                case_data["test_case_id"],
                case_data["title"],
                case_data["scenario_type"],
                case_data["preconditions"],
                json.dumps(
                    case_data["steps"],
                    ensure_ascii=False
                ),
                case_data["test_data"],
                case_data["expected_result"],
                case_data["priority"],
                json.dumps(
                    case_data.get("assumptions", []),
                    ensure_ascii=False
                ),
                case_id
            )
        )

        return cursor.rowcount > 0


def delete_test_case(case_id):
    """
    Delete an individual test case.
    """

    with get_connection() as connection:

        cursor = connection.execute(
            """
            DELETE FROM test_cases
            WHERE id = ?
            """,
            (case_id,)
        )

        return cursor.rowcount > 0


def delete_requirement(requirement_id):
    """
    Delete a requirement and its related test cases.
    """

    with get_connection() as connection:

        cursor = connection.execute(
            """
            DELETE FROM requirements
            WHERE id = ?
            """,
            (requirement_id,)
        )

        return cursor.rowcount > 0