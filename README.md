# 🧪 AI Test Case Generator Agent

**An Agentic AI-powered application that converts natural-language software requirements into structured manual test cases using a locally running Large Language Model (LLM).**

## 📌 Project Overview

The AI Test Case Generator Agent is designed to simplify the software testing process by automatically generating manual test cases from plain-English software requirements.

Users can enter requirements such as login, registration, or password validation. The AI agent analyzes the requirement, identifies important conditions, and generates relevant positive, negative, and edge-case scenarios.

The application allows users to review, edit, delete, save, retrieve, and export generated test cases.

## 🎯 Project Objectives

- Understand software requirements written in natural language.
- Identify the main functionality and testing conditions.
- Generate positive test scenarios.
- Generate negative test scenarios.
- Generate edge-case scenarios.
- Provide test steps, test data, and expected results.
- Assign High, Medium, and Low priorities.
- Validate AI-generated responses using Pydantic.
- Edit and delete generated test cases.
- Store previous results using SQLite.
- Export test cases into CSV format.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web application interface |
| Ollama | Local LLM execution |
| Llama 3.1 (8B) | Requirement understanding and test generation |
| LangChain | LLM integration |
| Pydantic | Data validation |
| SQLite | Database and history management |
| Pandas | Data processing and CSV export |
| Git | Version control |
| GitHub | Project hosting |

## 📂 Project Structure

```text
ai-test-case-generator-agent/
│
├── app.py
├── agent.py
├── test_case_generator.py
├── prompts.py
├── database.py
├── export_utils.py
├── requirements.txt
├── .gitignore
└── README.md
```

The application also creates its SQLite history database automatically when it runs.

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-test-case-generator-agent
```

### 2. Create a Virtual Environment

```bash
py -3.11 -m venv venv
```

### 3. Activate Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Install Ollama

Download Ollama:

https://ollama.com/download

### 6. Download the Local AI Model

```bash
ollama pull llama3.1:8b
```

Verify the model:

```bash
ollama list
```

### 7. Run the Application

```bash
streamlit run app.py
```

Open the application:

```text
http://localhost:8501
```

## 🔄 Application Workflow

1. User enters a software requirement.
2. The AI agent analyzes the requirement.
3. Important conditions and missing information are identified.
4. Relevant testing scenario categories are selected.
5. Ollama generates structured test cases.
6. Python and Pydantic validate the generated response.
7. Test cases are displayed in the Streamlit interface.
8. Users can edit or delete test cases.
9. Results are stored in SQLite.
10. Users can retrieve previous results and download CSV files.

## 🧪 Example Input

```text
A registered user should be able to log in
using an email address and password.
The system should allow valid credentials
and reject incorrect credentials.
```

### Expected Test Scenario Categories

| Scenario Type | Example |
|---|---|
| Positive | Login with valid credentials |
| Negative | Login with incorrect email |
| Negative | Login with incorrect password |
| Negative | Submit empty credentials |
| Edge | Boundary input validation where applicable |

*Generated test cases depend on the actual requirement and explicitly identified assumptions.*

## ✨ Key Features

### 1. Requirement Analysis
Analyzes natural-language requirements and identifies feature conditions.

### 2. AI Test Case Generation
Generates positive, negative, and edge-case scenarios using a local LLM.

### 3. Structured Test Cases
Provides:
- Test Case ID
- Test Case Title
- Scenario Type
- Preconditions
- Test Steps
- Test Data
- Expected Result
- Priority

### 4. Test Case Management
Allows users to edit and delete generated test cases.

### 5. SQLite History
Stores generated requirements and test cases for future reference.

### 6. CSV Export
Exports generated test cases into downloadable CSV files.

### 7. Error Handling
Handles empty inputs, unclear requirements, invalid model responses, and database errors.

## 🗄️ Database

SQLite is used to maintain persistent application history.

The database stores:
- Original requirements
- Generation timestamps
- Test case identifiers
- Scenario categories
- Preconditions
- Test steps
- Test data
- Expected results
- Priorities

## 🔍 Testing Scenarios

The application can be tested using:

1. Empty requirement input.
2. Registration functionality.
3. Login functionality.
4. Password validation.
5. Negative scenario generation.
6. Unclear requirements.
7. Test case editing.
8. Test case deletion.
9. Saving and retrieving history.
10. CSV export.

## ⚠️ Limitations

- Generated test cases depend on requirement clarity.
- Local LLM performance depends on available system resources.
- Unspecified business rules cannot be reliably inferred.
- AI-generated test cases require human review.
- The application generates manual test cases and does not execute actual software tests.

## 🚀 Future Enhancements

- Integration with Selenium for automated testing.
- Support for additional local and cloud LLMs.
- Test case generation for API testing.
- Export to Excel and PDF.
- Advanced requirement analysis.
- Test coverage analysis.
- Integration with Jira and other test management tools.

## 📌 Conclusion

The AI Test Case Generator Agent demonstrates a basic Agentic AI workflow by combining natural-language requirement understanding, scenario selection, local LLM integration, structured response validation, database management, and CSV export.

It helps beginner QA testers, developers, and software testing students prepare structured manual test cases more efficiently.

---
