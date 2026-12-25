import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.llm_service import (
    NOT_FOUND_MESSAGE,
    LLMServiceError,
    build_grounded_prompt,
    generate_grounded_answer,
)


def test_build_grounded_prompt_includes_context_and_page_metadata():
    chunks = [
        {
            "chunk_id": "doc1_p1_c0",
            "page_number": 1,
            "text": "Employees receive 24 annual leaves per year.",
        }
    ]
    messages = build_grounded_prompt("How many leaves?", chunks)

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert "passive reference DATA" in messages[0]["content"]
    assert NOT_FOUND_MESSAGE in messages[0]["content"]

    assert messages[1]["role"] == "user"
    assert "[Page 1 | doc1_p1_c0]" in messages[1]["content"]
    assert "Employees receive 24 annual leaves per year." in messages[1]["content"]
    assert "Question: How many leaves?" in messages[1]["content"]


def test_generate_grounded_answer_missing_api_key_raises():
    with pytest.raises(LLMServiceError, match="LLM_API_KEY is not configured"):
        generate_grounded_answer(
            question="How many leaves?",
            context_chunks=[],
            api_key="",
            base_url="https://api.openai.com/v1",
            model="gpt-4o-mini",
        )
