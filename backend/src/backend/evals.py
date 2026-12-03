from dataclasses import dataclass
from backend.constants import VECTOR_DB_PATH 
from backend.llm_judges import judges
from backend.rag import rag_agent
from pydantic_evals import Dataset
from backend.cases import cases


table = 


dataset = Dataset(
    name = "juai_rules",
    cases=cases,
    evaluators=[
        *judges
    ]
)

async def run_coach(prompt:str) -> str:
    """this coach is evaluated"""
    result = await rag_agent.run(prompt, deps=table[])
    return result.output


async def main():
    report = await dataset.evaluate(run_coach)
    report.print()


if __name__ == "__main__":
    asyncio.run(main())

