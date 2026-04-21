"""Shared LLM instance used by all agents."""

from langchain_groq import ChatGroq
from config import settings


def get_llm(temperature: float | None = None) -> ChatGroq:
    return ChatGroq(
        api_key=settings.groq_api_key,
        model_name=settings.llm_model,
        temperature=temperature if temperature is not None else settings.llm_temperature,
        max_tokens=4096,
    )
