import re

from dotenv import load_dotenv
from lancedb.embeddings import get_registry
from lancedb.pydantic import LanceModel, Vector
from pydantic import BaseModel, Field, computed_field, field_validator

from backend.constants import LAW_URL

load_dotenv()


# embedding model here:
embedding_model = get_registry().get(
    "cohere").create(name="embed-multilingual-v3.0")


# Class Paragraf is used to create the vector embeddings
class Paragraph(LanceModel):
    chunk_id: str
    paragraph_nr: str
    # content and embed_text contains same
    content: str = embedding_model.SourceField()
    embedding: Vector(embedding_model.ndims()
                      ) = embedding_model.VectorField()  # type: ignore


# BaseModel class for prompt
class Prompt(BaseModel):
    prompt: str = Field(
        description="prompt from user. If the prompt is empty consider it as missing."
    )


# Response from RAG
# - title is read from the first line of the retrieved content ("12 kap. <rubrik>")
class RagResponse(BaseModel):
    # paragraph_nr and title are optional so the frontend can skip the source
    # line when the answer is not based on chapter 12
    paragraph_nr: str | None = Field(
        default=None,
        description="Number of the paragraph the answer is based on, e.g. '26' or '6 a'. Must be one of the retrieved paragraphs. Only use '2' if the question is mainly about the amount limits; otherwise choose the paragraph that covers the deduction itself. Leave empty (null) if the answer is not based on any retrieved paragraph, e.g. when the question is outside chapter 12."
    )
    # law_nr: str = Field(description="law number in this format 'Lag()") - only one law
    title: str | None = Field(
        default=None,
        description="Heading of that paragraph: the text after '12 kap.' on the first line of its retrieved content, e.g. 'Arbetsresor'. Leave empty (null) if paragraph_nr is empty."
    )
                       
    answer: str = Field(
        description="Answer in Swedish, based only on the retrieved paragraphs."
    )

    # The model sometimes writes "None" as text instead of null
    @field_validator("paragraph_nr", "title", mode="before")
    @classmethod
    def empty_to_none(cls, value):
        if isinstance(value, str) and value.strip().lower() in ("", "none", "null"):
            return None
        return value

    # Link to the paragraph, built in code so the model can't invent addresses.
    # A computed field is not part of the schema sent to the model,
    # but it is included in the JSON the API returns.
    @computed_field
    @property
    def url(self) -> str | None:
        if not self.paragraph_nr:
            return None
        # Only digits, optionally followed by a letter, e.g. "26" or "6 a"
        anchor = self.paragraph_nr.replace(" ", "")
        if not re.fullmatch(r"\d+[a-z]?", anchor):
            return None
        return f"{LAW_URL}#K12P{anchor}"

# Detta dunkar inte att ha med för modellen verkar det som - ta bort??
#     abstained: bool = Field(
#     description="True if the answer cannot be found in the retrieved paragraphs."
# )
