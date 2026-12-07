import asyncio

import logfire
from pydantic_evals import Dataset
from pydantic_evals.evaluators import MaxDuration, MaxModelRequests

from backend.cases import cases
from backend.data_models import RagResponse
from backend.eval_models import CorrectParagraph
from backend.llm_judges import language_judge
from backend.rag import rag_agent

logfire.configure()
logfire.instrument_pydantic_ai()

dataset = Dataset(
    name="juai_rules",
    cases=cases,
    evaluators=[  # gäller ALLA cases
        CorrectParagraph(),
        MaxModelRequests(5),
        MaxDuration(60),
        language_judge,
    ],
)


async def run_agent(prompt: str) -> RagResponse:
    result = await rag_agent.run(prompt)
    return result.output


async def main():
    report = await dataset.evaluate(run_agent, max_concurrency=2)
    report.print(include_input=True, include_output=True)


if __name__ == "__main__":
    asyncio.run(main())
