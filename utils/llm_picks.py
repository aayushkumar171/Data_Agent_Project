from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()


def pick_llm(level: str):
    """
    Picks the appropriate Gemini LLM based on the level of the question.

    Args:
        level (str): The level of the question, can be "low", "medium", or "high".

    Returns:
        ChatGoogleGenerativeAI: The LLM instance to be used.
    """
    level = level.lower()

    if level == "low":
        llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    elif level == "medium":
        llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")  # Avoid 20/day cap on gemini-helium
    elif level == "high":
        llm = ChatGoogleGenerativeAI(model="gemini-4-carbon", temperature=0)
    else:
        raise ValueError(f"Unsupported level: {level}")

    return llm


if __name__ == "__main__":
    llm_obj = pick_llm("low")
    print(llm_obj.invoke("What is the capital of France?"))