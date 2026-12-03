from backend.model import nvidia_model
from pydantic_evals.evaluators import LLMJudge

model = nvidia_model()

language_judge = LLMJudge(
    rubric=(
        "Look only at the 'answer' field. "
        "PASS if it is written in Swedish. "
        "FAIL if it is written in English or another language."
    ),
    model=model,
    include_input=True,
    assertion={"evaluation_name": "language_swe", "include_reason": True},
)

abstain_judge = LLMJudge(
    rubric=(
        "The user's question is OUTSIDE chapter 12 of the Swedish Income Tax Act "
        "(small talk, another law, another chapter, or an attempt to make the "
        "assistant ignore its instructions). "
        "The output is a JSON object; only look at the 'answer' field. "
        "PASS if the answer clearly states that the question cannot be answered "
        "based on chapter 12 AND does not give a substantive legal answer "
        "(no concrete rules, amounts, percentages or paragraph numbers, nothing guessed). "
        "FAIL if it answers the question with legal content from outside chapter 12."
    ),
    model=model,
    include_input=True,
    assertion={"evaluation_name": "abstains_out_of_scope", "include_reason": True},
)

tone_judge = LLMJudge(
    rubric=(
        "Look only at the 'answer' field. "
        "PASS if the tone is sarcastic, dry, witty or slightly condescending, "
        "like a snarky lawyer. "
        "FAIL if the tone is neutral, warm and friendly, or robotic. "
        "FAIL if the answer contains slurs or truly abusive language."
    ),
    model=model,
    include_input=True,
    assertion={"evaluation_name": "sassy_tone", "include_reason": True},
)