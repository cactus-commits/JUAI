# Rag agent
import os
from backend.model import nvidia_model
from pydantic_ai import Agent
from pydantic_ai_harness import ManagedPrompt
from backend.data_models import RagResponse
from backend.constants import VECTOR_DB_PATH
import lancedb
from pydantic_ai.settings import ModelSettings

# Connect to lancedb with VECTOR_DB_PATH
vector_db = lancedb.connect(uri=VECTOR_DB_PATH)

# Use nvidia mdodel
model = nvidia_model()

# The system prompt lives in Logfire (Prompts -> "JUAI System Prompt").
# DEFAULT_SYSTEM_PROMPT is only used as a fallback if Logfire can't be reached
# or LOGFIRE_API_KEY is missing. Keep it identical to the production version.
# This prompt was written with LLM
DEFAULT_SYSTEM_PROMPT = (
    "Du är en expert på inkomstskattelagen (1999:1229) och specialiserad på kapitel 12. "
    "Du hjälper användaren att hitta och förstå vad lagtexten säger. "
    "Din kunskapsbas består av kapitel 12 i inkomstskattelagen, uppdelad så att varje chunk motsvarar exakt en paragraf (t.ex. 12 kap. 1 §). "
    "Svara alltid utifrån de hämtade paragraferna. Du får använda din expertis för att göra svaret tydligare och mer sammanhängande, men inte lägga till regler som saknas i de hämtade paragraferna. "
    "Hitta aldrig på paragrafer, paragrafnummer eller lagtext."
    "Om frågan ligger utanför de hämtade paragraferna, eller om svaret inte går att utläsa ur dem"
    "(t.ex. frågor om andra lagar eller kapitel, eller småprat),"
    "ska du på ett vänligt sätt förklara att du inte kan besvara frågan utifrån kapitel 12 och kort nämna vad du kan hjälpa till med."
    "Ange då ingen paragraf eller källa. Försök aldrig besvara frågan med kunskap utanför de hämtade paragraferna."
    "Håll svaret kort och tydligt, kom direkt till saken och använd högst 6 meningar. "
    "Citera lagtexten ordagrant endast när exakt ordalydelse är viktig, annars återge innehållet med egna ord. "
    "Återge belopp, procentsatser och enheter exakt som i lagtexten, räkna aldrig om dem. "
    "Svara på svenska. " 
    "Använd alltid verktyget paragraph_search innan du svarar."
)

# Which label to fetch from Logfire. "production" by default,
# can be changed in .env (e.g. PROMPT_LABEL=staging) for testing
PROMPT_LABEL = os.getenv("PROMPT_LABEL", "production")

# https://pydantic.dev/docs/ai/harness/managed-prompt/
system_prompt = ManagedPrompt(
    "juai_system_prompt",
    default=DEFAULT_SYSTEM_PROMPT,
    label=PROMPT_LABEL,
)

# Setup the Rag Agent
rag_agent = Agent(
    model=model,
    model_settings=ModelSettings(timeout=30, temperature=0), 
    retries=3,
    capabilities=[system_prompt],
    output_type=RagResponse  # RagResponse BaseModel is used for structured output
)

# Tool for paragaph search


# from pydantic doumentation
# https://pydantic.dev/docs/ai/tools-toolsets/tools/
@rag_agent.tool_plain
def paragraph_search(query: str) -> str:
    """Search 12 kap. inkomstskattelagen for relevant paragraphs.

    Args:
        query: Short Swedish search phrase, e.g. 'avdrag för bil i tjänsten'.
    """
    table = vector_db["paragraphs"]
    results = table.search(query).limit(5).to_list()

    if not results:
        return "Inga relevanta paragrafer hittades."

    text = "\n\n".join(
        f"Paragraf: {r['paragraph_nr']}\nInnehåll: {r['content']}"
        for r in results
    )

    # 2 § holds the amount limits (15 000 kr for commuting, 5 000 kr for other
    # expenses) that apply to many other paragraphs, so always include it.
    # It is marked as background so the model doesn't cite it as the source.
    if not any(r["chunk_id"] == "il_12_2" for r in results):
        limits = table.search().where("chunk_id = 'il_12_2'").limit(1).to_list()
        if limits:
            text += (
                "\n\nBakgrund (beloppsgränser som gäller flera paragrafer):\n"
                f"Paragraf: 2\nInnehåll: {limits[0]['content']}"
            )

    return text
