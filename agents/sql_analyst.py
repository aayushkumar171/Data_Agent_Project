import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_picks import pick_llm
from utils.database import DatabaseUtil
from models.schema import AgentSchema, JudgeSchema
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import StateGraph, START, END


def _extract_text(content) -> str:
    """Safely convert Gemini response content (string or list of blocks) to plain text."""
    if isinstance(content, list):
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        ).strip()
    return str(content).strip()


def _get_db_config() -> dict:
    return {
        "host": os.environ["host"],
        "port": int(os.environ.get("port", 3306)),
        "user": os.environ["user"],
        "password": os.environ["password"],
        "database": os.environ["database"],
    }


# -------------------------------------- AI Agent Code --------------------------------------

def curate_ques(state: AgentSchema) -> AgentSchema:
    user_question = state.user_question

    llm = pick_llm("low")
    response = _extract_text(llm.invoke(f"Curate the following question: {user_question}").content)

    state.curated_ques = response
    state.messages = state.messages + [HumanMessage(content=response)]
    return state


def prompt_query_context(state: AgentSchema) -> AgentSchema:
    curated_question = state.curated_ques
    db_name = os.environ["database"]

    obj = DatabaseUtil(_get_db_config())
    schema_info = obj.schema_details(db_name)
    obj.close()

    prompt = f"""
    You are an SQL analyst agent. Your task is to convert the user's natural language
    query into a valid MySQL query that can be executed on the database. You are provided
    with the user's original query and the schema details of the database, including
    table names, column names, data types, and sample data for each table.
    Unless the user explicitly asks for a specific number of rows, always limit the output to 10 rows.
    Note - Return ONLY the raw executable SQL query with no explanation, no comments, and no markdown code fences.

    User's Original Query: {curated_question}

    Database Schema Details:
    {schema_info}
    """

    state.prompt_query_context = prompt
    return state


def generate_sql(state: AgentSchema) -> AgentSchema:
    prompt = state.prompt_query_context

    llm = pick_llm("medium")
    raw_sql = _extract_text(llm.invoke(prompt).content)

    # Strip markdown fences like ```sql ... ``` if Gemini adds them
    sql_query = raw_sql.strip()
    if sql_query.startswith("```"):
        sql_query = sql_query.strip("`").strip()
        if sql_query.lower().startswith("sql"):
            sql_query = sql_query[3:].strip()

    state.generated_sql_query = sql_query
    return state


def is_safe_sql(state: AgentSchema) -> AgentSchema:
    sql_query = state.generated_sql_query

    llm = pick_llm("medium")
    llm_judge = llm.with_structured_output(JudgeSchema)

    prompt = f"""
    You are an SQL Judge for data security. Your task is to determine whether the SQL query is
    safe or not. The SQL query should only be used for data retrieval and should not modify the
    database in any way. It must not contain INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE,
    or any other command that changes the structure or content of the database.
    If the SQL query is safe, respond with 'Yes'; otherwise respond with 'No'.
    Additionally, provide comments explaining your decision.
    Here's the SQL query to evaluate:
    {sql_query}
    """

    response = llm_judge.invoke(prompt).model_dump()
    state.is_safe = response["answer"]
    state.comments = response["comments"]
    return state


def canceled_sql(state: AgentSchema) -> AgentSchema:
    comments = state.comments

    state.final_answer = (
        f"The generated SQL query was deemed unsafe to execute. "
        f"The reason provided by the judge is: {comments}. "
        f"Therefore, the SQL query will not be executed."
    )
    state.messages = state.messages + [AIMessage(content=state.final_answer)]
    return state


def execute_sql(state: AgentSchema) -> AgentSchema:
    sql_query = state.generated_sql_query

    obj = DatabaseUtil(_get_db_config())
    execution_result = obj.execute_sql(sql_query)
    obj.close()

    state.sql_query_execution_result = str(execution_result)
    return state


def represent_final_answer(state: AgentSchema) -> AgentSchema:
    execution_result = state.sql_query_execution_result
    curated_question = state.curated_ques

    llm = pick_llm("low")

    prompt = f"""
    You are an SQL analyst agent. Your task is to provide a final answer to the user based on the
    execution result of the SQL query and the user's original question. The final answer should be
    concise, clear, and directly address the user's query. Avoid including any SQL code or technical
    details. If the execution result is empty or does not provide a clear answer, explain this clearly.

    Here is the execution result: {execution_result}
    Here is the user's original question: {curated_question}
    """

    llm_response = _extract_text(llm.invoke(prompt).content)

    state.final_answer = llm_response
    state.messages = state.messages + [AIMessage(content=llm_response)]
    return state


# ------------------------------------------- Graph Building -------------------------------------------

sql_agent_graph = StateGraph(AgentSchema)

# Nodes
sql_agent_graph.add_node("curate_ques", curate_ques)
sql_agent_graph.add_node("prompt_query_context", prompt_query_context)
sql_agent_graph.add_node("generate_sql", generate_sql)
sql_agent_graph.add_node("is_safe_sql", is_safe_sql)
sql_agent_graph.add_node("canceled_sql", canceled_sql)
sql_agent_graph.add_node("execute_sql", execute_sql)
sql_agent_graph.add_node("represent_final_answer", represent_final_answer)

# Edges
sql_agent_graph.add_edge(START, "curate_ques")
sql_agent_graph.add_edge("curate_ques", "prompt_query_context")
sql_agent_graph.add_edge("prompt_query_context", "generate_sql")
sql_agent_graph.add_edge("generate_sql", "is_safe_sql")


def is_safe_sql_edge(state: AgentSchema) -> str:
    if state.is_safe.lower() == "yes":
        return "execute_sql"
    return "canceled_sql"


sql_agent_graph.add_conditional_edges(
    "is_safe_sql",
    is_safe_sql_edge,
    {
        "execute_sql": "execute_sql",
        "canceled_sql": "canceled_sql"
    }
)

sql_agent_graph.add_edge("canceled_sql", END)
sql_agent_graph.add_edge("execute_sql", "represent_final_answer")
sql_agent_graph.add_edge("represent_final_answer", END)

# Compile the Graph
sql_analyst = sql_agent_graph.compile()


if __name__ == "__main__":
    # Safe diagram rendering (won't crash if mermaid.ink times out)
    try:
        img_bytes = sql_analyst.get_graph().draw_mermaid_png(max_retries=3, retry_delay=2.0)
        with open("sql_analyst_graph.png", "wb") as f:
            f.write(img_bytes)
    except Exception as e:
        print(f"Skipping PNG render ({e}). ASCII graph:")
        sql_analyst.get_graph().print_ascii()

    input_schema = {
        "messages": [],
        "user_question": "What are the different types of Payment Methods we have in our database",
        "curated_ques": "",
        "prompt_query_context": "",
        "generated_sql_query": "",
        "is_safe": "No",
        "comments": "",
        "sql_query_execution_result": "",
        "final_answer": ""
    }

    sql_analyst_response = sql_analyst.invoke(input_schema)
    print(sql_analyst_response["final_answer"])
    print("********************************")
    print(sql_analyst_response["generated_sql_query"])
    print("********************************")
    print(sql_analyst_response["sql_query_execution_result"])