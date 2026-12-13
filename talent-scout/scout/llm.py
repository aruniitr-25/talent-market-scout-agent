"""Model setup. One place to change provider or model."""
import os

from langchain.chat_models import init_chat_model
from langchain_core.runnables import RunnableLambda

DEFAULT_MODEL = "google_genai:gemini-3.5-flash-lite"


def chat_model():
    return init_chat_model(os.getenv("LLM_MODEL", DEFAULT_MODEL), temperature=0, max_retries=3)


def structured(schema):
    """An LLM that must answer in `schema`, retried if the answer is malformed."""
    def require(result):
        if result is None:
            raise ValueError("model returned no structured output")
        return result

    chain = chat_model().with_structured_output(schema) | RunnableLambda(require)
    return chain.with_retry(stop_after_attempt=3)
