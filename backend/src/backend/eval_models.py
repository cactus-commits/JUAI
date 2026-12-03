from dataclasses import dataclass

from backend.data_models import RagResponse
from pydantic_evals.evaluators import Evaluator, EvaluatorContext


@dataclass
class CorrectParagraph(Evaluator[str, RagResponse]):
    """Deterministisk koll: valde modellen rätt paragraf (eller None utanför scope)?"""

    def evaluate(self, ctx: EvaluatorContext[str, RagResponse]) -> bool:
        actual = ctx.output.paragraph_nr
        if actual is not None:
            actual = actual.replace(" ", "")
        return actual == ctx.expected_output