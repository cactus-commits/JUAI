from backend.model import nvidia_model
from pydantic_evals.evaluators import LLMJudge

model = nvidia_model()

judges = [
    LLMJudge(
        rubric=("The answer must be written in Swedish. "
            "FAIL if the output is written in English or another language. "
            "PASS if it is in Swedish. "
            ),
            model=model,
            include_input=True,
            assertion={"evaluation_name": "languange_swe", "include_reason": True}
    ),
]



# kolla rätt språk

# rätt paragraf

# rätt url?

# kolla att den svarar som den ska om den inte kan svarapå frågan 

# prompt injection - kan inte hämta från andra paragrafer - testa att den gör det

# light tone - svarsspråket - hur den svarar
