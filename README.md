<p align="center">
  <img src="frontend/src/frontend/logo/image.png" width="300",>
</p>

<p align="center"><em>Ask questions about Swedish law in plain language and get answers grounded in the actual legal text.</em></p>


  <p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Pydantic_AI-E92063?logo=pydantic&logoColor=white" alt="Pydantic AI">
  <img src="https://img.shields.io/badge/LanceDB-5B5BD6" alt="LanceDB">
  <img src="https://img.shields.io/badge/RAG-Retrieval--Augmented_Generation-0A7B83" alt="RAG">
  <img src="https://img.shields.io/badge/LLM_Judge-8A2BE2" alt="LLM Judge">
  <img src="https://img.shields.io/badge/Evals-F59E0B" alt="Evals">
  <img src="https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Azure-0078D4?logo=microsoftazure&logoColor=white" alt="Azure">
  <img src="https://img.shields.io/badge/Terraform-844FBA?logo=terraform&logoColor=white" alt="Terraform">
  <img src="https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white" alt="GitHub Actions">
  <img src="https://img.shields.io/badge/Logfire-E520E9?logo=pydantic&logoColor=white" alt="Logfire">
  <img src="https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white" alt="uv">
</p>



## Project description

Legal texts are hard to understand for most people. JUAI makes them accessible
through a chatbot built on Retrieval-Augmented Generation (RAG).

- The law (*Inkomstskattelagen kap 12*) is split into smaller chunks at section (paragraf) level.
- The chunks are embedded and stored in a vector database.
- When a user asks a question, the most relevant sections are retrieved and passed
  to an LLM, which answers in plain language and **references the sections it used**.

> ⚠️ JUAI is a school project and does not provide legal advice.

### Features
- Chat with the law in plain Swedish
- Answers with source references to specific sections
- Observability, prompt versioning and evaluation (LLM judge) in Logfire
- Automated build and deployment to Azure with CI/CD

### Collaborators
|Name | Github |
|-----|-----------|
Lisa Yllander | https://github.com/LisaYllander92
Miranda Lyng  | https://github.com/mirandalyng
Rickard Garnau | https://github.com/rickard-garnau
Alexandra Kaktus | https://github.com/cactus-commits

## Tech stack

| Area | Technology |
|------|------------|
| Language & packages | ![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white) |
| Backend | ![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white) ![Pydantic](https://img.shields.io/badge/Pydantic-E92063?logo=pydantic&logoColor=white) |
| Frontend | ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) |
| Agent | ![Pydantic AI](https://img.shields.io/badge/Pydantic_AI-E92063?logo=pydantic&logoColor=white) |
| RAG & vector database | ![RAG](https://img.shields.io/badge/RAG-0A7B83) ![LanceDB](https://img.shields.io/badge/LanceDB-5B5BD6) |
| LLMOps & evaluation | ![Logfire](https://img.shields.io/badge/Logfire-E520E9?logo=pydantic&logoColor=white) ![Evals](https://img.shields.io/badge/Evals-F59E0B) ![LLM Judge](https://img.shields.io/badge/LLM_Judge-8A2BE2) |
| Containers | ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white) |
| Cloud & IaC | ![Azure](https://img.shields.io/badge/Azure-0078D4?logo=microsoftazure&logoColor=white) ![Terraform](https://img.shields.io/badge/Terraform-844FBA?logo=terraform&logoColor=white) |
| CI/CD | ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white) |

## Architecture
*Created in gitdiagram* \
**Tip** *Click on the picture to explore the project and code further*

[![Architecture diagram of cactus-commits/juai](https://gitdiagram.com/cactus-commits/juai/diagram.png)](https://gitdiagram.com/cactus-commits/juai?utm_source=readme&utm_medium=picture)

### Full project diagram 
![Architecture diagram of cactus-commits/juai](docs/images/diagram.png)


## Setup

### Prerequisites
- [Git](https://git-scm.com/)
- [uv](https://docs.astral.sh/uv/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (must be running)

### 1. Clone the repo
```bash
git clone https://github.com/cactus-commits/JUAI.git
cd JUAI
```

### 2. Install packages and dependencies
```bash
uv sync --all-packages
```

### 3. Set up environment variables
Copy the example file and fill in your own values:
```bash
cp .env.example .env
```
See [.env.example](.env.example) for all required variables.

### 4. Test with Docker
> **To test locally:** change the image tags for the frontend and backend in
> `docker-compose.yml` to `latest`, for example:
> ```yaml
> services:
>   backend:
>     image: <your-registry>/juai-backend:latest -- with Azure
>     image: backend:latest -- without Azure
> ```

Build the images and start the containers:
```bash
docker compose up -d --build
docker compose ps
```

Verify that everything works:
- Backend API docs: http://localhost:8000/docs
- Frontend: http://localhost:8501 (ask a question in the app)

Shut everything down:
```bash
docker compose down
```

### 5. Deploy to Azure (CI/CD)
Follow the full guide: [CI/CD setup →](docs/CI_CD_setup.md)

To remove all deployed Azure resources:
```bash
terraform destroy
```

## Project structure

```
JUAI/
├── backend/
│   ├── pyproject.toml              # Backend dependencies
│   └── src/
│       ├── backend/
│       │   ├── __init__.py
│       │   ├── api.py              # FastAPI app and endpoints
│       │   ├── cases.py            # Test cases for evals
│       │   ├── constants.py        # Shared constants (model names, paths, settings)
│       │   ├── data_models.py      # Pydantic models for API requests/responses
│       │   ├── eval_models.py      # Pydantic models for eval inputs/outputs
│       │   ├── evals.py            # Evaluation pipeline (runs cases and scores answers)
│       │   ├── llm_judges.py       # LLM judge prompts and logic for grading answers
│       │   ├── model.py            # Pydantic AI agent and LLM setup
│       │   ├── parsing.py          # Parsing and chunking of the legal texts
│       │   └── rag.py              # Retrieval from LanceDB
│       ├── ingestion.py            # Embeds chunks and loads them into LanceDB
│       ├── scrape/
│       │   ├── data/               # Scraped raw data
│       │   └── scrape_skatteverket.ipynb  # Notebook for scraping Skatteverket
│       └── vector_db/
│           └── paragraphs.lance    # LanceDB vector store (one row per paragraph)
├── docker-compose.yaml             # Runs backend and frontend locally
├── dockerfiles/
│   ├── backend.dockerfile          # Image for the FastAPI backend
│   └── frontend.dockerfile         # Image for the Streamlit frontend
├── frontend/
│   ├── pyproject.toml              # Frontend dependencies
│   └── src/
│       └── frontend/
│           ├── __init__.py
│           └── app.py              # Streamlit chat interface
├── infra/                          # Terraform (Azure infrastructure as code)
│   ├── acr.tf                      # Azure Container Registry
│   ├── api.tf                      # Backend app deployment
│   ├── input-variables.tf          # Input variables
│   ├── outputs.tf                  # Outputs (e.g. URLs)
│   ├── providers.tf                # Terraform and Azure provider config
│   ├── random.tf                   # Random suffixes for unique resource names
│   ├── resource-group.tf           # Azure resource group
│   ├── terraform.tfstate           # Terraform state (should not be committed)
│   └── web_app.tf                  # Frontend web app deployment
├── pyproject.toml                  # uv workspace root
└── uv.lock                         # Locked dependency versions
```

## Way of working
- Kanban board and issues in GitHub Projects
- Feature branches + pull requests with review
- Shared documentation - see: [daily_log.md](docs/daily_log.md)

## Sources
- [AIOps course repo](https://github.com/AIgineerAB/AI_ops)
- [Ragbit code along repo](https://github.com/kokchun/ragbit)
- [PydanticAI](https://pydantic.dev/docs/ai/overview/)
- [Logfire](https://pydantic.dev/logfire?utm_source=google&utm_medium=cpc&utm_campaign=24160342447&utm_content=197177515857&gad_source=1&gad_campaignid=24160342447&gbraid=0AAAABBZFkYGj9D_C8WgwV5qvRMinKIZDe)
- [SlowAPI](https://slowapi.readthedocs.io/)
- [FireCrawl](https://www.firecrawl.dev/signin?redirect=%2Fapp%2Ft%2FeDxkiPVYDr9%2Fplayground%3Fendpoint%3Dscrape&view=signinfirecrawl)
- [Nvidia](https://build.nvidia.com/models)
- [Cohere](https://dashboard.cohere.com/)
- *We've also used LLM (claude) for error-handling, formatting, README and some small code issues*
