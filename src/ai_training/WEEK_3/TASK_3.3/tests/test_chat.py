from llm_client import get_llm_response
from langchain.chain import run_chain


def test_both_chains_work():
    message = "What is Python?"

    old_result = get_llm_response(message)
    langchain_result = run_chain(message)

    assert isinstance(old_result, str)
    assert isinstance(langchain_result, str)

    print("Old result:", old_result)
    print("LangChain result:", langchain_result)