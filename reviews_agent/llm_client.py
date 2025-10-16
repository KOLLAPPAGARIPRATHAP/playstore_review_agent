# llm_client.py
from dotenv import load_dotenv
import os
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# If ChatGroq not installed or you want to mock, wrap imports in try/except.
try:
    from langchain_groq.chat_models import ChatGroq
    llm = ChatGroq(
        model="llama3-8b-8192",
        temperature=0.2,
        max_tokens=512,
        api_key=GROQ_API_KEY,
    )
except Exception as e:
    # If import fails, set llm to None and functions should gracefully fallback.
    print("Warning: ChatGroq import failed or unavailable:", e)
    llm = None


def ask_llm(prompt: str) -> str:
    """
    Send prompt to Groq LLM and return text. If LLM not available, returns empty string.
    """
    if llm is None:
        return ""
    try:
        res = llm.invoke(prompt)
        # ChatGroq's response object shape may vary; adjust if necessary.
        return getattr(res, "content", str(res)).strip()
    except Exception as e:
        print("LLM call failed:", e)
        return ""
