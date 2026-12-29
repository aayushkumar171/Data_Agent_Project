# 🤖 Agentic AI - Data Agent

A sophisticated multi-agent system for intelligent data processing and analysis using LangGraph. I worked on this project to practise modern Agentic AI technologies and to document what I learned along the way—specifically implementing a complete agentic architecture with specialized sub-agents for **MySQL** operations and **ETL workflows** powered by the **Google Gemini API**.

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [What I Built & Learned](#what-i-built--learned)
- [Prerequisites](#prerequisites)
- [Installation & How to Run](#installation--how-to-run)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Usage](#usage)
- [Agent Descriptions](#agent-descriptions)
- [Data Models](#data-models)
- [Examples](#examples)
- [Security Features](#security-features)
- [Environment Variables Reference](#environment-variables-reference)
- [Troubleshooting](#troubleshooting)
- [Performance Considerations](#performance-considerations)
- [Contributing](#contributing)
- [License](#license)
- [Credits & Acknowledgements](#-credits--acknowledgements)
- [Author & Support](#author--support)
- [Learning Resources](#learning-resources)

---

## 🎯 Overview

**Agentic AI Data Agent** is an intelligent system that processes natural language queries and routes them to specialized agents for execution. The main agent acts as an intelligent router that understands user intent and delegates tasks to either the **SQL Analyst Agent** (for MySQL database queries) or the **ETL Analyst Agent** (for data extraction and transformation operations).

This project showcases modern AI engineering practices including:
- Multi-agent orchestration with **LangGraph**
- Intelligent routing based on natural language understanding
- Safety validation for SQL queries
- Tool-based agent architecture
- Dynamic **Gemini** model selection based on task complexity

---

## 🏗️ Architecture

The system follows a hierarchical agent architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                    Data Agent (Router)                      │
│         Routes user queries to appropriate sub-agents       │
└────────────────────┬────────────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
    ┌──────────────┐        ┌──────────────┐
    │ SQL Analyst  │        │ ETL Analyst  │
    │   Agent      │        │   Agent      │
    └──────────────┘        └──────────────┘
         │                       │
         ├─► Query Curation      ├─► Extract Load
         ├─► Schema Context      ├─► Transform Load
         ├─► SQL Generation      └─► Code Execution
         ├─► Safety Validation   
         ├─► Query Execution     
         └─► Answer Generation   
```

### State Flow

1. **User Input** → Natural language query
2. **Router Node** → Classifies query as SQL or ETL
3. **Agent Dispatch** → Routes to appropriate sub-agent
4. **Processing** → Each agent processes the task using Gemini
5. **Output** → Returns structured result to user

---

## ✨ Features

### Core Capabilities

- **Intelligent Query Routing**: Automatically classifies user queries as SQL or ETL operations
- **SQL Analysis Agent**:
  - Natural language to **MySQL** query conversion
  - Automatic schema context gathering from `information_schema`
  - SQL safety validation (prevents harmful operations)
  - Query execution on **MySQL** database
  - Intelligent query refinement

- **ETL Agent**:
  - API data extraction (JSON to structured formats)
  - Data transformation using Pandas
  - Multi-format support (CSV, JSON, Parquet)
  - Dynamic code generation based on user requirements
  - Safe code execution

- **Tiered Gemini LLM Selection**:
  - Low-complexity queries: Fast, cost-effective Gemini model (`gemini-3.5-flash-lite`)
  - Medium-complexity queries: Balanced Gemini model (`gemini-helium`)
  - High-complexity queries: High-capability Gemini model (`gemini-4-carbon`)

- **Safety & Validation**:
  - SQL query safety checking
  - Protection against database modifications (`INSERT`, `UPDATE`, `DELETE`, `DROP`, etc.)
  - Input validation and sanitization
  - Structured output validation using Pydantic

---

## 💡 What I Built & Learned

Through building this project, I gained hands-on experience with:
- **Multi-Agent Orchestration**: Designing stateful workflows, conditional edges, and tool-calling loops using **LangGraph**.
- **MySQL Integration**: Migrating and adapting database utilities to use `mysql-connector-python`, handling `caching_sha2_password` authentication with `cryptography`, managing foreign key checks during bulk CSV loads, and inspecting MySQL schemas dynamically.
- **Google Gemini API**: Using `langchain-google-genai` exclusively for routing, structured Pydantic outputs, tool binding, and handling Gemini's content block responses and rate limits.
- **Prompt & Safety Engineering**: Building an LLM-as-a-Judge node to block unsafe SQL queries before execution and cleaning markdown fences from generated Python/SQL code.
- **Modern Python Tooling**: Managing virtual environments, dependencies, and script execution with `uv`.

---

## 📦 Prerequisites

- Python 3.12+
- **MySQL** database (MySQL 8.0+ recommended)
- **Google Gemini API key** (from Google AI Studio)
- `uv` (recommended) or `pip`

---

## 🚀 Installation & How to Run

### 1. Clone the Project

```bash
git clone https://github.com/aayushkumar171/Data_Agent_Project.git
cd Data_Agent_Project
```

### 2. Install Dependencies

```bash
uv sync
```

This creates the virtual environment and installs the dependencies listed in `pyproject.toml`, including:
- **langchain**: Core LLM framework
- **langgraph**: Multi-agent orchestration
- **langchain-google-genai**: Google Gemini API integration
- **pandas**: Data processing
- **mysql-connector-python** & **cryptography**: MySQL driver and authentication support
- **pydantic**: Data validation
- **python-dotenv**: Environment configuration

### 3. Environment Configuration

Create a `.env` file in the root directory:

```env
# Gemini LLM Configuration
GEMINI_API_KEY=your_gemini_api_key

# MySQL Database Configuration
host=localhost
port=3306
user=root
password=your_password
database=data_agent_db
```

### 4. Load Sample Data into MySQL

Make sure your MySQL server is running and the target database exists, then run:

```bash
uv run python feed_db.py
```

This creates the `users`, `vehicles`, `rides`, `payments`, and `ratings` tables and loads the CSV datasets from the `data/` folder.

### 5. Run the Project

```bash
# Run the main Data Agent (Router + SQL + ETL)
uv run python main.py

# Or run individual agents directly
uv run python agents/sql_analyst.py
uv run python agents/etl_analyst.py
```

---

## 📁 Project Structure

```
Data_Agent/
├── agents/                          # Agent implementations
│   ├── __init__.py
│   ├── data_agent.py               # Main router agent
│   ├── sql_analyst.py              # SQL query agent
│   └── etl_analyst.py              # ETL operations agent
│
├── models/                          # Data models
│   ├── __init__.py
│   └── schema.py                   # Pydantic schemas for state management
│
├── utils/                           # Utility modules
│   ├── __init__.py
│   ├── database.py                 # MySQL utilities
│   ├── etl_tools.py                # ETL operations toolkit
│   └── llm_picks.py                # Gemini LLM selection logic
│
├── data/                            # Data directory
│   ├── extract/                     # Extracted data storage
│   ├── transform/                   # Transformed data storage
│   ├── payments.csv                 # Sample dataset
│   ├── ratings.csv                  # Sample dataset
│   ├── rides.csv                    # Sample dataset
│   ├── users.csv                    # Sample dataset
│   └── vehicles.csv                 # Sample dataset
│
├── main.py                          # Entry point
├── feed_db.py                       # MySQL database initialization script
├── pyproject.toml                   # Project metadata and dependencies
└── README.md                        # This file
```

---

## ⚙️ Configuration

### LLM Selection (`utils/llm_picks.py`)

The `pick_llm()` function intelligently selects the appropriate **Gemini** model based on complexity:

```python
from utils.llm_picks import pick_llm

# Select based on complexity
llm_fast = pick_llm("low")        # gemini-3.5-flash-lite for simple queries & routing
llm_balanced = pick_llm("medium") # gemini-helium for balanced performance
llm_powerful = pick_llm("high")   # gemini-4-carbon for complex code generation
```

### Database Configuration (`utils/database.py`)

```python
import os
from dotenv import load_dotenv
from utils.database import DatabaseUtil

load_dotenv()

conn_details = {
    "host": os.getenv("host"),
    "port": int(os.getenv("port", 3306)),
    "user": os.getenv("user"),
    "password": os.getenv("password"),
    "database": os.getenv("database")
}

db = DatabaseUtil(conn_details)
schema_info = db.schema_details(os.getenv("database"))
db.close()
```

---

## 💻 Usage

### Running the Data Agent

**Basic Usage:**

```python
from agents.data_agent import data_agent
from langchain_core.messages import HumanMessage

# Example: Extract data from API
response = data_agent.invoke({
    "messages": [
        HumanMessage(content="""
            I want to extract the data from the API endpoint 
            'https://pokeapi.co/api/v2/pokemon' and save it to 
            data/extract folder in CSV format
        """)
    ],
    "route_response": ""
})

print(response)
```

**SQL Query Example:**

```python
response = data_agent.invoke({
    "messages": [
        HumanMessage(content="""
            Show me the top 5 users with the highest ratings
        """)
    ],
    "route_response": ""
})
```

**ETL Example:**

```python
response = data_agent.invoke({
    "messages": [
        HumanMessage(content="""
            Transform the rides.csv data by filtering only rides 
            with rating > 4.5 and save to data/transform
        """)
    ],
    "route_response": ""
})
```

### Running from Command Line

```bash
# Run the main data agent
uv run python main.py

# Run individual agents
uv run python agents/sql_analyst.py
uv run python agents/etl_analyst.py
```

---

## 🤖 Agent Descriptions

### 1. **Data Agent (Main Router)**
**File:** `agents/data_agent.py`

**Responsibility:** 
- Receives natural language user queries
- Classifies queries as either SQL or ETL operations
- Routes queries to appropriate sub-agents
- Aggregates results and returns to user

**Components:**
- **Router Node**: Uses Gemini with structured output to classify query intent
- **Conditional Routing**: Routes to SQL or ETL based on classification
- **Graph Orchestration**: Manages workflow using LangGraph

---

### 2. **SQL Analyst Agent**
**File:** `agents/sql_analyst.py`

**Responsibility:**
- Converts natural language queries to **MySQL**
- Handles all database query operations
- Validates query safety
- Executes queries and returns results

**Workflow:**
1. **Query Curation** - Refines user question for clarity
2. **Context Gathering** - Fetches MySQL database schema details
3. **Prompt Construction** - Creates detailed context for Gemini
4. **SQL Generation** - Generates MySQL query using Gemini
5. **Safety Check** - Validates query safety
6. **Query Execution** - Executes validated query on MySQL
7. **Answer Generation** - Formats and returns results

**Safety Features:**
- Prevents execution of dangerous commands (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`)
- Validates query before execution
- Automatic result limiting to 10 rows (unless specified)
- Schema validation against the MySQL database

---

### 3. **ETL Analyst Agent**
**File:** `agents/etl_analyst.py`

**Responsibility:**
- Handles data extraction from APIs
- Performs data transformation using Pandas
- Manages data loading to various formats
- Executes code safely in a controlled environment

**Workflow:**
1. **Tool Binding** - Attaches ETL tools to Gemini
2. **User Intent Understanding** - Analyzes transformation requirements
3. **Tool Selection** - Chooses appropriate ETL operation
4. **Code Generation** - Generates Pandas code for transformation using Gemini
5. **Safe Execution** - Executes generated code in a controlled environment
6. **Result Reporting** - Returns execution status and generated code

**Supported Tools:**
- **extract_load_tool**: Extract from API → Load to storage
- **transform_load_tool**: Transform data using Pandas → Load result

**Supported Formats:**
- CSV (default)
- JSON (Lines or Records)
- Parquet

---

## 📊 Data Models

### AgentSchema (SQL Agent State)
```python
class AgentSchema(BaseModel):
    messages: List                    # Conversation messages
    user_question: str                # Original user query
    curated_ques: str                 # Refined question
    prompt_query_context: str         # Database context + prompt
    generated_sql_query: str          # Generated MySQL query
    is_safe: Literal["Yes", "No"]     # Safety validation result
    comments: str                     # Safety check comments
    sql_query_execution_result: str   # Query result
    final_answer: str                 # Final formatted answer
```

### ETLAgentSchema (ETL Agent State)
```python
class ETLAgentSchema(BaseModel):
    messages: List                    # Conversation messages
```

### RouterSchema (Query Classification)
```python
class RouterSchema(BaseModel):
    answer: Literal["sql", "etl"]     # Query classification
    comments: str                     # Reasoning for classification
```

### DataAgentSchema (Main Agent State)
```python
class DataAgentSchema(BaseModel):
    messages: List                    # All conversation messages
    route_response: str               # Router decision (sql/etl)
```

---

## 📚 Examples

### Example 1: Database Query

**User Query:**
```
"Show me the average rating for each vehicle type"
```

**Processing:**
1. Router classifies as SQL query
2. SQL Agent fetches MySQL schema
3. Generates: `SELECT vehicle_type, AVG(rating) FROM rides GROUP BY vehicle_type LIMIT 10;`
4. Validates safety ✓
5. Executes on MySQL and returns results

---

### Example 2: Data Extraction

**User Query:**
```
"Extract the data from 'https://pokeapi.co/api/v2/pokemon' and save it as CSV"
```

**Processing:**
1. Router classifies as ETL operation
2. ETL Agent selects `extract_load_tool`
3. Makes API request to endpoint
4. Normalizes JSON response
5. Saves to `data/extract/extracted_data.csv`

---

### Example 3: Data Transformation

**User Query:**
```
"Transform rides.csv to filter only rides with rating > 4.0 and save as JSON"
```

**Processing:**
1. Router classifies as ETL operation
2. ETL Agent analyzes requirement
3. Generates Pandas code to filter and transform
4. Executes code safely
5. Saves result to `data/transform/` in JSON format

---

## 🔐 Security Features

✅ **SQL Safety Validation**
- Query inspection before execution
- Blocks destructive operations
- Database structure protection

✅ **Safe Code Execution**
- Controlled Python code execution
- Input validation
- Error handling and reporting

✅ **Environment Security**
- Credentials stored in `.env` (not in code)
- Sensitive data protection
- Proper exception handling

---

## 🛠️ Development

### Adding a New Agent

1. Create a new agent file in the `agents/` directory
2. Define the state schema in `models/schema.py`
3. Implement agent nodes using LangGraph
4. Add routing logic in `agents/data_agent.py`
5. Update documentation

### Extending ETL Tools

Add new tools in `utils/etl_tools.py`:

```python
@tool
def new_tool(param: str) -> str:
    """Tool description"""
    # Implementation
    pass
```

### Customizing LLM Selection

Modify `utils/llm_picks.py` to adjust:
- Gemini model selection criteria
- Temperature and parameters
- Token limits
- Response format

---

## 📝 Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | `AIza...` |
| `host` | MySQL host | `localhost` |
| `port` | MySQL port | `3306` |
| `user` | MySQL user | `root` |
| `password` | MySQL password | `your_password` |
| `database` | MySQL database name | `data_agent_db` |

---

## 🚨 Troubleshooting

### Issue: "Database connection failed" / `caching_sha2_password` error
**Solution:** Verify MySQL is running, credentials in `.env` are correct, and `cryptography` is installed (`uv add --upgrade mysql-connector-python cryptography`).

### Issue: "API key not valid" / `401 UNAUTHENTICATED`
**Solution:** Ensure `GEMINI_API_KEY` is set correctly in `.env` with no extra quotes or spaces, and that the **Generative Language API** is enabled for your key.

### Issue: `429 RESOURCE_EXHAUSTED` (Rate Limit)
**Solution:** Free-tier Gemini models have daily request limits (for example, `gemini-helium`). Switch `"medium"` in `utils/llm_picks.py` to `gemini-3.5-flash-lite` or wait for the daily quota reset.

### Issue: "SQL query unsafe"
**Solution:** The query contains destructive operations. Reformulate as a `SELECT` query only.

### Issue: "Module not found"
**Solution:** Activate the virtual environment and reinstall dependencies with `uv`.

---

## 📈 Performance Considerations

- **Query Complexity**: Low-complexity queries use `gemini-3.5-flash-lite` to save quota and latency
- **Database Optimization**: Add indexes for frequently queried MySQL columns
- **API Rate Limiting**: Respect rate limits of external APIs and the Gemini free tier
- **Memory Usage**: Large dataset transformations may require optimization

---

## 🤝 Contributing

Contributions are welcome! Please ensure:

1. Code follows existing style
2. All agents have proper documentation
3. New features include state schemas
4. Security implications are considered
5. Tests are added for new functionality

---

## 📄 License

This project is part of my personal AI engineering portfolio and learning journey.

---

## 🙏 Credits & Acknowledgements

This project was learned from and inspired by **Ansh Lmaba https://www.youtube.com/@AnshLambaJSR (PROFILE_LINK)** through their youtube https://youtu.be/7yOmi4IX-Rs?si=ECXfPgjaIOK7KIEF.

**My contributions and changes:**

- [Change 1 you actually made]
- [Change 2 you actually made]

---

## 👨‍💻 Author & Support

Built and maintained as a personal showcase project to explore Agentic AI, LangGraph, Gemini, and MySQL. For questions, issues, or suggestions, feel free to open an issue or reach out.

---

## 🎓 Learning Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Documentation](https://python.langchain.com/)
- [Google Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [MySQL Documentation](https://dev.mysql.com/doc/)

---

**Last Updated:** December 2026
**Version:** 0.1.0
