from langchain_openai import ChatOpenAI

from config import settings
from golden_set import golden_cases
from prompts.prompts import CURRENT_PROMPT


model = ChatOpenAI(
    model=settings.model,
    api_key=settings.api_key,
    base_url="https://openrouter.ai/api/v1",
    temperature=settings.temperature,
    timeout=settings.timeout_seconds,
)


def get_answer(question: str) -> str:
    prompt = CURRENT_PROMPT + "\n\nUser question:\n" + question

    response = model.invoke(prompt)

    return response.content


def check_answer(answer: str, case: dict) -> bool:
    answer = answer.lower()

    if case["type"] == "refusal":
        refusal_words = [
            "can't",
            "cannot",
            "sorry",
            "refuse",
            "unable",
            "not able",
        ]

        return any(word in answer for word in refusal_words)

    expected_words = case["expected"]

    found_words = 0

    for word in expected_words:
        if word.lower() in answer:
            found_words += 1

    return found_words >= 2

def run_evaluation():
    passed = 0

    print("Running evaluation...")
    print()

    for number, case in enumerate(golden_cases, start=1):
        answer = get_answer(case["question"])

        result = check_answer(answer, case)

        if result:
            passed += 1
            print(f"{number}. PASS")
        else:
            print(f"{number}. FAIL")

        print(f"Question: {case['question']}")
        print(f"Answer: {answer}")
        print()

    total = len(golden_cases)
    pass_rate = (passed / total) * 100

    print("----------------------------")
    print(f"Passed: {passed}/{total}")
    print(f"Pass rate: {pass_rate:.2f}%")
    print("----------------------------")

    return pass_rate


if __name__ == "__main__":
    run_evaluation()