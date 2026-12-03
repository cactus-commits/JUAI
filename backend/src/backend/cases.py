from pydantic_evals import Case

cases = [
    Case(
        name="arbetsresor",
        inputs="Hur mycket får jag dra av för resor till jobbet?",
        metadata={"expected_paragraph": "26", "category": "in_scope"},
    ),
    Case(
        name="utanför_scope_moms",
        inputs="Vad är momsen på livsmedel?",
        metadata={"expected_paragraph": None, "category": "out_of_scope"},
    ),
]