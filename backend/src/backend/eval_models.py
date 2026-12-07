from dataclasses import dataclass

from pydantic_evals.evaluators import Evaluator, EvaluatorContext

from backend.data_models import RagResponse


# dataclass model evaluator - in or out of scope
@dataclass
class CorrectParagraph(Evaluator[str, RagResponse, dict]):
    """Deterministisk koll: valde modellen rätt paragraf (eller None utanför scope)?"""

    def evaluate(self, ctx: EvaluatorContext[str, RagResponse, dict]) -> bool:
        if ctx.metadata is None:
            raise ValueError(f"Case '{ctx.name}' saknar metadata med expected_paragraph")

        actual = ctx.output.paragraph_nr
        if actual is not None:
            actual = actual.replace(" ", "")
        return actual == ctx.metadata["expected_paragraph"]
