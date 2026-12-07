import os

import logfire
from fastapi import FastAPI, HTTPException, Request
from pydantic_ai.exceptions import ModelAPIError, UnexpectedModelBehavior
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

# import ragagent
from backend.data_models import Prompt
from backend.rag import rag_agent

# https://slowapi.readthedocs.io/
limiter = Limiter(key_func=get_remote_address)
# Limit per IP. All users behind the Streamlit server share it
RATE_LIMIT = os.getenv("RATE_LIMIT", "20/minute")
# Setup fastapi
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler) 


# Initialize Logfire (reads from .env)
logfire.configure()

# Trace Pydantic AI agent runs
logfire.instrument_pydantic_ai()

# Trace incoming FastAPI requests
logfire.instrument_fastapi(app)


# Endpoint for JUAI - bot
@app.post("/JUAI/ask")
@limiter.limit(RATE_LIMIT)
async def rag_documentation(query: Prompt, request: Request):
    # The user query is the prompt that the agent runs
    # HTTPException from FastAPI docs
    # https://fastapi.tiangolo.com/tutorial/handling-errors/
    # ModelAPIError: parent class of all model API errors
    # UnexpectedModelBehavior: e.g. the output could not be parsed after all retries
    try:
        result = await rag_agent.run(query.prompt)
    except (ModelAPIError, UnexpectedModelBehavior) as err:
        raise HTTPException(
            status_code=503,
            detail="Tjänsten svarar inte, försök igen",
        ) from err

    return result.output
