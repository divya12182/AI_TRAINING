from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

from config import settings


prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant."),
        ("human", "{message}"),
    ]
)


model = ChatOpenAI(
    model=settings.model,
    api_key=settings.api_key,
    base_url="https://openrouter.ai/api/v1",
    temperature=settings.temperature,
    timeout=settings.timeout_seconds,
)


parser = StrOutputParser()


chain = prompt | model | parser


def run_chain(message: str) -> str:
    return chain.invoke({"message": message})