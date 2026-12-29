import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_picks import pick_llm
from utils.etl_tools import ETLTools
from models.schema import ETLAgentSchema
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
from langchain_core.tools import tool


# ------------------------------------ AGENT TOOLS ------------------------------------ #

@tool
def extract_load_tool(url: str, output_folder: str, format: str) -> str:
    """
    This tool extracts the data from the API (url) and loads it into the
    desired location (output_folder).

    Args:
        url (str): The API endpoint from which to extract data.
        output_folder (str): The folder where the extracted data will be saved.
        format (str): The format in which to save the extracted data (csv, json, parquet).

    Returns:
        str: A message indicating the success or failure of the operation.
    """
    etl_tools = ETLTools()
    return etl_tools.extract_load(url, output_folder, format)


@tool
def transform_load_tool(input_file_path: str, output_folder: str, output_format: str, user_question: str) -> str:
    """
    This tool transforms the data from the specified file and loads it into the
    desired location (output_folder).

    Args:
        input_file_path (str): The path to the file containing the data to be transformed.
        output_folder (str): The folder where the transformed data will be saved.
        output_format (str): The format in which to save the transformed data (csv, json, parquet).
        user_question (str): The transformation instructions from the user.

    Returns:
        str: A message indicating the success or failure of the operation.
    """
    etl_tools = ETLTools()
    top_3_rows = etl_tools.transform_load_context(input_file_path)

    llm = pick_llm("high")

    prompt = f"""
You are a Python Data Analyst who uses Pandas to analyze data.
Provide only the Pandas code that performs the requested ETL operation on the file: {input_file_path}
Do not provide any explanation, comments, or markdown formatting — only executable Python code.

Create the Pandas DataFrame from {input_file_path}, transform it according to the user's question,
and save the transformed output in {output_folder} in {output_format} format.

User's question: {user_question}
Sample data (top 3 rows):
{top_3_rows}
"""

    response = llm.invoke(prompt).content

    # Handle case where Gemini returns a list of content blocks instead of a plain string
    if isinstance(response, list):
        response = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in response
        )

    # Strip markdown code fences if present
    pandas_code = response.strip()
    if pandas_code.startswith("```"):
        pandas_code = pandas_code.strip("`").strip()
        if pandas_code.lower().startswith("python"):
            pandas_code = pandas_code[len("python"):].strip()

    results = etl_tools.execute_code(pandas_code)

    return (
        f"The data is transformed and saved at {output_folder} in {output_format} format.\n\n"
        f"Pandas Code Executed:\n{pandas_code}\n\n"
        f"Execution Result:\n{results}"
    )


# Toolkit
tools = [extract_load_tool, transform_load_tool]

llm = pick_llm("medium")
llm_bind = llm.bind_tools(tools)


# ------------------------------------ AGENT GRAPH ------------------------------------ #

def llm_node(state: ETLAgentSchema):
    system_prompt = SystemMessage(
        content=(
            "You are a Python Data Analyst with access to tools that can extract and load data, "
            "and transform and load data. Perform the right ETL operations based on the user's question. "
            "Once the operation is performed, inform the user clearly and end the conversation."
        )
    )

    final_answer = llm_bind.invoke([system_prompt] + state.messages)
    state.messages = state.messages + [final_answer]
    return state


def tool_node(state: ETLAgentSchema):
    """
    Invokes the appropriate tool based on the LLM's tool call.
    """
    tools_results = []
    tools_by_name = {t.name: t for t in tools}
    tool_calls = state.messages[-1].tool_calls

    for tool_call in tool_calls:
        selected_tool = tools_by_name[tool_call["name"]]
        observation = selected_tool.invoke(tool_call["args"])
        tools_results.append(
            ToolMessage(content=str(observation), tool_call_id=tool_call["id"])
        )

    state.messages = state.messages + tools_results
    return state


def is_tool_call(state: ETLAgentSchema):
    if state.messages[-1].tool_calls:
        return "tool_node"
    return "end"


# Build Graph
etl_analyst_graph = StateGraph(ETLAgentSchema)
etl_analyst_graph.add_node("llm_node", llm_node)
etl_analyst_graph.add_node("tool_node", tool_node)

etl_analyst_graph.add_edge(START, "llm_node")
etl_analyst_graph.add_conditional_edges(
    "llm_node",
    is_tool_call,
    {
        "tool_node": "tool_node",
        "end": END
    }
)
etl_analyst_graph.add_edge("tool_node", "llm_node")

etl_analyst = etl_analyst_graph.compile()


if __name__ == "__main__":
    try:
        img_bytes = etl_analyst.get_graph().draw_mermaid_png(max_retries=3, retry_delay=2.0)
        with open("etl_analyst_graph.png", "wb") as f:
            f.write(img_bytes)
    except Exception as e:
        print(f"Skipping PNG render ({e}). ASCII graph:")
        etl_analyst.get_graph().print_ascii()

    response = etl_analyst.invoke(
        {
            "messages": [
                HumanMessage(
                    content="I want to extract the data from the API endpoint '[https://pokeapi.co/api/v2/pokemon](https://pokeapi.co/api/v2/pokemon)' and save it to data/extract folder in the csv format"
                )
            ]
        }
    )

#   response = etl_analyst.invoke(
#    {
#        "messages": [
#            HumanMessage(
#                content=(
#                    r"I want to transform the data stored in 'D:\Projects\Data_Agent\data\extract\extracted_data.csv' "
#                    r"and save the transformed data in the 'D:\Projects\Data_Agent\data\transform' folder in csv format. "
#                    r"The transformation should filter the data to show bulbasaur pokemon only."
#                )
#            )
#        ]
#    }
# )

    print(response)