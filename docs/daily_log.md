## Här skriver vi vad som gjorts under dagen.

```md
### Datum - Rubrik

#### Medverkande:

#### Beskrivning:

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil

#### Todo: (om det är något särskilt som ska göras härnäst. Antingen att ta vid/granska eller göra för att vara up to date)
```
--- 

### 23/11 - Setup och backlog

#### Medverkande: Lisa, Miranda, Rickard

#### Beskrivning:
- Skapat issues i github projects (backlog)
- satt upp uv enviornment och struktur, installerat dependencies
- Lagt in git_commands (git regler för projektet)
- lagt till mappen dockerfiles och .dockerignore
- lagt in Nvidia-modellen i model.py i backend/src/backend

#### Information: 
- README 
- .dockerignore
- model.py

#### Todo:
1. skapa eget brach
2. Kör kommandon:
```bash
git pull origin main
uv sync --all-packages
```
3. skapa en .env fil med strukturen: 
```
NVIDIA_API_KEY=
LOGFIRE_TOKEN=
FIRECRAWL_API_KEY=
```

### 24/11 - Scraping, Structure and LanceDB

#### Medverkande: Miranda, Lisa, Rickard 

#### Beskrivning:
- kollat skatteverket.se/robots.txt
- Skapade data_models.py 
    - LanceModel för vector embedding
    - Basemodel för svar från RAG, samt prompt 
- Satte upp vektordatabas i LanceDB (#16)
- Skapade constants.py
    - DATA_PATH och VECTOR_DB_PATH
- Skapade ingestion.py
    - setup_vector_db: skapar tabellen "paragraphs" enligt Paragraph
    - ingest_paragraphs: lägger in paragrafer i tabellen

##### Scraping:
- Testade crawl först men valde att scrapa hela sidan för att sedan plocka ut kapitel 12
- Se backend/src/scrape/scrape_skatteverket.ipynb
- Datan sparades ned i backend/src/scrape/data/raw

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil

- Se issue 09 i backlog för ytterligare information om does and don't s 
- Skapade data_models.py i backend/src/backend 
- backend/src/scrape/data/raw
- backend/src/scrape/scrape_skatteverket.ipynb
- Vi har testat ingestion.py med test-paragrafer 

---


### 25/11 - Test for chunking in paragraphs 

#### Medverkande: Miranda 

#### Beskrivning: 
- Delade upp markdown-filen kap12.md paragraf för paragraf 
- testade embedding model och lancemodel för att testa vector embedding på datan 
- göra rader av paragraferna för och dela upp dem (splitta vid ny paragraf)
- testade med lancedb connection 
- skapade table 
- adderade raderna
- testade att söka i vector databasen

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- i chunk_test.ipynb 

#### Todo: (om det är något särskilt som ska göras härnäst. Antingen att ta vid/granska eller göra för att vara up to date)

- uppdatera chunking i ingestion.py och paragraph(lancemodel), Ragresponse i models.py 

--- 


### 26/11 - embed_text i Paragraph

#### Medverkande: Alex

#### Beskrivning:
- Lagt till fältet `embed_text` i `Paragraph` (data_models.py)
- Flyttat `SourceField()` från `content` till `embed_text`. Nu är det `embed_text` som blir vektor, inte bara `content`
- `embed_text` = rubrik + paragrafnummer + paragraftext, t.ex. "Maximibelopp och normalbelopp\n11 § Maximibeloppet är..."
- `content` är kvar som ren paragraftext, den visar vi för användaren
- Uppdaterat testparagraferna i ingestion.py (1 § och 26 §) med `embed_text`
- Testat ingestion.py, 26 § kommer som bästa träff på "får jag dra av resor till jobbet?"

#### Information:
- backend/src/backend/data_models.py
- backend/src/ingestion.py
- Varför: många paragrafer säger inte själva vad de handlar om (ex. 12 kap. 11 §). Ämnet står i rubriken, och den var inte med i vektorn innan

### 26/11 - Uppdaterat RagResponse

#### Medverkande: Alex

#### Beskrivning:
- Lagt till `abstained: bool` i `RagResponse`, så att systemet kan säga att svaret inte finns i lagtexten
- Skrivit om descriptions (engelska):
    - "retrieved file" → "retrieved paragraphs", eftersom datan ligger i LanceDB och inte i filer
    - `answer` ska vara på svenska och bara bygga på de hämtade paragraferna
    - `paragraph_nr` har exempel på format ('26', '6 a') och måste vara en av de hämtade paragraferna
- Kommenterat bort `law_nr`, eftersom det alltid är samma lag 
-  Kommenterat bort `filename` och `filepath`. Hos oss är källan en paragraf, inte en egen fil, så `paragraph_nr` och `title` räcker

#### Information:
- backend/src/backend/data_models.py

#### ToDo: 
- Den som skriver parsern för kap12.md måste fylla i `embed_text` för varje paragraf: f"{title}\n{paragraph_nr} § {content}"
- Alla rader måste ha `embed_text`, annars kraschar table.add() (fältet får inte vara tomt)
- Nästa steg: parser som gör om kap12.md till paragrafer


### 26 / 11 - Setup agent, fastapi och connection till logfire och lancedb 

#### Medverkande: Miranda 

#### Beskrivning:
**api.py**
- Setup FastAPI 
- Initialize logfire till pydantic_ai och fastapi(app)
- Skapat endpoint för fråga i fastapi 
- testat den i Swagger ui 

**rag.py**
- setup agent med nvidia_model 
- connection till lancedb 
- system_prompt - nu är den hårdkodad (V1)
- skapa agenten för rag med output baserat på ragresponse - modellen för struktur 

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- rag.py (agenten och system-prompt)
- Swagger UI:
    -  i backend/src/backend 
    - kör kommando:
        ```bash
         uv run uvicorn api:app --reload
        ```
#### Todo: (om det är något särskilt som ska göras härnäst. Antingen att ta vid/granska eller göra för att vara up to date)

- system_prompt 
    - testa olika prompts i logfire 
    - hämta dem på rätt sätt och inte hårdkodat som nu 
    - gör detta med hjälp av lable e.g. latest

- Testa agenten mot databasen
    - när databasen är uppsatt i lancedb testa agenten mot denna 

- tool 
    - om vi vill ha någon tool för agenten ska denna ligga i rag.py 

---

### 26/11 - Parsing/chunking

#### Medverkande: Lisa

#### Beskrivning: 
- skapat parsing.py:
    - i backend som chunkar upp och parsar markdown filen med kap 12
    - delar upp texten så att varje rubrik hamnar ovanför paragrafen
- ändrat i data_models.py och ingestion.py
    - tog bort title, ebmed_text (ger samma som content)
    - lade till och ändrade i ingestion så att vi får med det chunkade texten


#### Information: 
- data_models.py
- ingestions.py
- pasring.py

#### Todo:
- göra en tool för rag så att den kan hitta databasen


### 26 / 11 - agent tool plain 

#### Medverkande: Miranda
#### Beskrivning: 
- tog bort   abstained: bool = Field i data_models då det inte fungerade 
- skapade ett tool_plain för agenten (detta behövs för att kunna få ett svar då agenten måste veta när den ska användas)
- skrev ut svaret utan embeddings 
- satte default om ingen paragraph hittas 
- testade i swagger UI 

#### Information: 
- rag.py 
- data_models.py 

#### Todo:
- se över svaret i tool om det är bra nog 

```bash
uv run ingestion.py # behövs för att få in data i lancedb 
```

---

### 29/11 - Felhantering, timeout och rate limiting
### 28/11 - Parsing/chunking, Streamlit

#### Medverkande: Rickard

#### Beskrivning:
- Timeout på modellanropet: model_settings=ModelSettings(timeout=30) i Agent (rag.py). Samma mönster som AI_ops lektion 12.
- try/except runt rag_agent.run i api.py. Fångar ModelAPIError, basklassen för fel från modellens API: timeout, rate limit hos NVIDIA, fel API-nyckel, server nere. Svarar med 503 och "Tjänsten svarar inte, försök igen" i stället för en krasch med 500.
- Rate limiting med slowapi: max 5 frågor per minut per IP-adress på /JUAI/ask. Över gränsen svarar API:t med 429.

#### Information:
- api.py, rag.py, backend/pyproject.toml, uv.lock
- Ny dependency: slowapi. Kör uv sync --all-packages efter pull.
- Testat i Swagger: fel NVIDIA_API_KEY i .env gav 503. Med gränsen tillfälligt satt till "2/hour" gav tre frågor 200, 200, 429.
- Källor: AI_ops 12_dockerize_rag/backend/src/backend/rag.py, FastAPI docs "Handling Errors", https://slowapi.readthedocs.io/
- Ändrat chunk_chapter i parsing.py
    - Rubriken '####' hamnade sist i föregående paragraf, t.ex stod "#### Arbetsresor"
    - Nu sparas senaste rubriken och läggs överst i rätt paragraf: "12 kap. Arbetsresor\n**26 §** ..."
    - chunk_id byggs från paragrafnumret i stället för en räknare. Förut var t.ex. 26 § il_12_28, nu är den il_12_26 (6 a § blir il_12_6a)
    - De två versionerna av 6 a § (upphör/träder i kraft 2027-01-01) får olika id: ` och il_12_6a_ny
    - Kört ingestion.py igen så databasen har de rättade chunkarna

- Ändrade description av title i RagResponse (data_models.py)
    - För att säkerställa att modellen kopierar rubriken från första raden i den hämtade paragrafen ("12 kap. <rubrik>") i stället för att hitta på en egen 

- rag.py
    - Lagt till i system_prompt: "Återge belopp, procentsatser och enheter exakt som i lagtexten, räkna aldrig om dem."
    - Tagit bort ur system_prompt: "Avsluta alltid med att ange vilka paragrafer du har använt som källa..." eftersom källan då kom med två gånger, en gång i svaret och en gång under rubriken Källa i frontenden

- app.py (frontend)
    - Chattgränssnitt i Streamlit med st.chat_input och historik i st.session_state (#26)
        - Mall: lektion 05 (JokeBot) för chatten, RAGbit (https://github.com/kokchun/ragbit) för anropet till backend
        - Varje svar visar källa längst ner: paragraf + rubrik
    - Visar felmeddelande om backend inte svarar med 200
    - Lagt till requests i frontend/pyproject.toml (behövs för Docker senare)


#### Information:
- backend/src/backend/parsing.py
- backend/src/backend/data_models.py
- backend/src/backend/rag.py
- frontend/src/frontend/app.py
- Varför parsing: rubriken säger ofta vad paragrafen handlar om (ex. 26 § "Arbetsresor"). Med rubriken i fel chunk hittade sökningen fel paragraf först
- Varför system_prompt: frågan "Får jag dra av resor till jobbet?" gav "2,50 kronor per mil", men 27 § säger "2 kronor och 50 öre för varje kilometer". Det blir tio gånger fel

#### Todo:
- Felhantering, timeouts och rate limiting i api.py (#23)
- Frontend behöver requests: kör uv sync --all-packages

---

### 30/11 - Systemprompt hämtas från Logfire

#### Medverkande: Alex

#### Beskrivning:
- Tagit bort den hårdkodade system_prompt i `rag.py`. Prompten hämtas nu från Logfire med `ManagedPrompt` (pydantic-ai-harness)
- Prompten heter `JUAI System Prompt` i Logfire (Prompts), i koden `juai_system_prompt`
    - v1 och v2 ligger som versioner i samma prompt
    - labeln `production` pekar på v2
- `DEFAULT_SYSTEM_PROMPT` finns kvar i `rag.py` som reserv om Logfire inte går att nå. Den ska vara samma som production-versionen
- Agenten får prompten via `capabilities=[system_prompt]` i stället för `system_prompt=`
- `PROMPT_LABEL` styr vilken label som hämtas. Om den saknas i .env används `production`

#### Information:
- backend/src/backend/rag.py, backend/pyproject.toml, uv.lock
- Ny dependency: pydantic-ai-harness[logfire]. Kör `uv sync --all-packages` efter pull
- Varför: förut behövde vi ändra koden för att byta prompt och kunde inte se vilken version som gav ett visst svar. Nu byter vi prompt genom att flytta labeln i Logfire (Managed Variables → prompt__juai_system_prompt → Values), utan att röra koden eller starta om
- `LOGFIRE_TOKEN` kan bara skicka loggar. För att hämta promptar behövs en API-nyckel med scope `project:read_variables` 
- Om API-nyckeln saknas används reservtexten utan något felmeddelande. Kolla i tracen i Logfire att spannen `Resolve variable prompt__juai_system_prompt` visar label production och version 2
- Docs: https://pydantic.dev/docs/ai/harness/managed-prompt/

#### Todo:
    1. Kolla att prompten heter `JUAI System Prompt` i Logfire.
    2. Spara v1 först och v2 sedan som versioner i samma prompt
    3. Sätt labeln `production` på v2 (Managed Variables → prompt__juai_system_prompt → Values)
    4. Skapa en API-nyckel med scope `project:read_variables` (Project → Settings → API keys) och lägg den i .env:
    ```
    LOGFIRE_API_KEY=
    ```
    5. Kör `uv sync --all-packages` och starta om backend
    6. Ställ en fråga och kolla i tracen att `Resolve variable prompt__juai_system_prompt` visar label production och version 2
- Lägg till `LOGFIRE_API_KEY` och `COHERE_API_KEY` i .env.example (#6)
---

### 30/11 - Prompttester v2 och v3

#### Medverkande: Alex

#### Beskrivning:
- Skapat 14 testfrågor med facit: vanliga frågor, exakta belopp, vardagsspråk, specialfall (6 a § i två versioner, upphävd 23 §), frågor utanför ämnet och prompt injection
- Testat v2: 10/14 helt rätt, 4 delvis. Rätt paragraf på alla frågor, exakta belopp, avstår på frågor utanför ämnet och klarar prompt injection
    - Brist: nämner inte 15 000 kr-gränsen för arbetsresor (2 §) om man inte frågar om den direkt
    - Brist: källraden visas även när boten inte kan svara, t.ex. "Källa: 12 kap. 1 §" på en fråga om bolåneränta
- Testat v3 (v2 + två meningar om att alltid söka efter beloppsgränser och återge villkor fullständigt): 9/14 helt rätt, 4 delvis, 1 fel
    - 15 000 kr kom med i vissa svar men inte alla
    - "2 kr 50 öre per mil" kom tillbaka (ska vara per kilometer), och ändringen till 70 % i 6 a § från 2027 saknades
- Beslut: v2 är kvar i production
- - Satt `temperature=0` i ModelSettings i `rag.py` så att svaren blir mer lika mellan körningar och testerna mer jämförbara

#### Information:
- docs/prompt_tests.md (frågor, bedömning per version och varför vi valt v2)
- Svaren för varje fråga finns som traces i Logfire
- Varför testfrågor: förut testade vi en fråga i taget på känsla. Med samma frågor och facit kan vi jämföra versioner rättvist och se om något som fungerade går sönder
- Regel för att byta version: en ny version får production bara om den får fler rätt på samma frågor, utan att någon fråga som var rätt blir fel
- Testa en ny version: sätt labeln `staging` på den i Logfire, lägg `PROMPT_LABEL=staging` i .env och starta om backend. Ta bort raden när testet är klart
- Lärdom: modellen svarar olika mellan körningar, så en del av skillnaden mellan v2 och v3 kan vara slump. Allt går inte heller att lösa i prompten. Källrad och länkar är säkrare att lösa i koden


### 1/12

#### Medverkande: Alex

### Källraden bara när svaret har en paragraf (#24)

#### Beskrivning:
- `paragraph_nr` och `title` i `RagResponse` är nu valfria. Fältbeskrivningen säger åt modellen att lämna dem tomma när svaret inte bygger på någon paragraf
- Modellen skrev ibland "None" som text i stället för null, så en validator gör om "None", "null" och tom text till None
- `app.py` visar källraden bara när `paragraph_nr` finns
- Testat: "Vad är räntan på bolån?" ger svar utan källa, "Får jag dra av resor till jobbet?" ger källa 26 § Arbetsresor

#### Information:
- backend/src/backend/data_models.py, frontend/src/frontend/app.py


### 2 § följer alltid med i sökningen (#13)

#### Beskrivning:
- 2 § har gränserna 15 000 kr (resor till jobbet) och 5 000 kr (övriga utgifter). `paragraph_search` lägger nu alltid till den sist, märkt som bakgrund, om den inte redan är bland de 5 träffarna
- Fältbeskrivningen för `paragraph_nr` säger att 2 § bara ska vara källa när frågan mest handlar om beloppsgränserna. Annars blir 2 § lätt källa för allt
- 21 § kapas inte. Den är 473 tokens och Cohere-modellen läser 512. Ingen annan paragraf är över 314
- Testat: "Får jag dra av resor till jobbet?" nämner 15 000 kr med källa 26 §. "Finns det någon gräns…" ger 2 §, vilket stämmer. Stålhättor ger fortfarande 32 §

#### Information:
- backend/src/backend/rag.py, backend/src/backend/data_models.py

#### Todo:
- Stålhättor nämner inte 5 000 kr-gränsen. Facit för fråga 5 i prompt_tests.md behöver uppdateras (#34)


### Länk till paragrafen i källraden (#21)

#### Beskrivning:
- Länken går till lagen på riksdagen.se. Där har varje paragraf ett eget ankare, t.ex. `#K12P26`, och adressen innehåller ingen utgåva som Skatteverkets
- `RagResponse` har fått fältet `url`. Det byggs i koden från `paragraph_nr`, så modellen kan inte hitta på adresser. Fältet skickas inte till modellen men kommer med i svaret från API:t
- `app.py` gör källraden till en länk
- Testat: alla 37 paragrafer i LanceDB får ett ankare som finns på sidan. "Får jag dra av resor till jobbet?" länkar till 26 §, "Vad är räntan på bolån?" ger `url: null` och ingen källa

#### Information:
- backend/src/backend/constants.py, backend/src/backend/data_models.py, frontend/src/frontend/app.py
- 6 a § finns i två versioner på Riksdagens sida, länken går till den första

### Högre rate limit och tydliga felmeddelanden (#68, #70)

#### Beskrivning:
- Backend ser bara Streamlit-serverns IP, så alla användare delade på 5 frågor i minuten. Testade flera samtidigt fick de "för många frågor" fast de bara ställt en fråga var
- Backend släpper nu igenom 20 frågor i minuten. Gränsen läses från `RATE_LIMIT` i .env, så den kan ändras i Docker och Azure utan att röra koden. Flera gränser skrivs med semikolon, t.ex. `20/minute;200/day`
- Gränsen i backend gäller alla tillsammans. Därför får varje användare dessutom ställa 5 frågor i minuten i frontend, annars kan en person ta allihop
- Förut kom en lång felkod på skärmen om backend var nere, och inget hände medan boten tänkte. Det såg trasigt ut. Nu snurrar en spinner medan svaret laddas, och vid fel kommer ett vanligt meddelande, t.ex. "för många frågor" eller "modellen svarar inte"
- Backend gav fel 500 när modellens svar inte gick att läsa. Nu blir det 503 med samma meddelande som när modellen inte svarar
- Testat: med `RATE_LIMIT=2/minute` stoppades tredje frågan, sjätte frågan inom en minut stoppas i frontend, och med backend avstängd kommer meddelandet i stället för en felkod

#### Information:
- backend/src/backend/api.py, frontend/src/frontend/app.py, .env.example

### Backend-adressen från .env (#69)

#### Beskrivning:
- Adressen till backend stod skriven rakt i koden. Nu läser frontend den från `BACKEND_URL` i .env. Står inget där används `http://127.0.0.1:8000`, så lokalt funkar allt som förut. I Docker och Azure ligger backend på en annan adress, och då sätts variabeln till den
- I variabeln står bara adressen, t.ex. `http://backend:8000`. Resten, `/JUAI/ask`, lägger koden till själv
- Frontend läste inte .env alls förut. Nu gör den det. Paketet som läser filen, `python-dotenv`, står i frontendens pyproject så att det följer med in i Docker-imagen
- Testat: utan `BACKEND_URL` kommer svaret som vanligt. Med en adress där ingen backend finns, `http://127.0.0.1:9999`, står det "JUAI går inte att nå just nu"

#### Information:
- frontend/src/frontend/app.py, frontend/pyproject.toml, uv.lock, .env.example
- Nytt paket, så `uv.lock` ändras. Det gör #30 och #35 också, så merga dem en i taget

### 2/12

#### Medverkande: Alex

### Layout och design i frontend (#27)

#### Beskrivning:
- Det användaren ser heter nu "Kan jag dra av det här?", både rubriken och fliken i webbläsaren. Repot, endpointen och prompten i Logfire heter fortfarande JUAI. Spinnern och felet när backend inte svarar säger inte JUAI längre
- När sidan laddas skriver boten fram en pratbubbla, en del i taget, om vad den kan och inte kan. Där står också att den inte minns förra frågan, eftersom bara den senaste frågan skickas till backend. Animationen körs bara första gången, annars hade den spelats upp vid varje fråga
- Disclaimern ligger under inmatningsfältet, så den syns hela tiden
- Tre exempelfrågor som knappar innan första frågan: resor till jobbet, maximibeloppet och räntan på bolån. Den sista visar att boten säger nej till frågor utanför 12 kap.
- Källan är en egen mindre rad under svaret, så den inte ser ut som en del av texten
- Knappen "Töm chatten" rensar historiken men inte gränsen på 5 frågor i minuten, annars kunde man komma runt den genom att tömma
- Färgerna ligger i `.streamlit/config.toml`
- Testat med Streamlits `AppTest` mot backend: alla tre knapparna ger svar, de försvinner efter första frågan, källraden har länk och saknas på bolånefrågan, och tömningen nollställer chatten

#### Information:
- frontend/src/frontend/app.py, .streamlit/config.toml
- Streamlit läser `config.toml` från mappen man startar i, så kör `streamlit run` från rotmappen. Dockerfilen för frontend (#29) måste kopiera med mappen

---

### 3/12 - Docker (#28–#32)

#### Medverkande: Rickard

#### Beskrivning:
- Skapat `dockerfiles/backend.dockerfile` och `dockerfiles/frontend.dockerfile` med `ragbit` (AI_ops lektion 12) som mall
- Skapat `docker-compose.yaml` med tjänsterna `backend` (port 8000) och `frontend` (port 8501)
    - frontend har `depends_on: backend` och `BACKEND_URL=http://backend:8000` under `environment:`
    - `environment:` skriver över `BACKEND_URL` i .env, så samma .env fungerar både lokalt och i Docker
- Frontend-imagen kopierar in `.streamlit/` från repo-roten (`COPY .streamlit .streamlit`). Streamlit letar efter `.streamlit/config.toml` i mappen den startas från, så utan raden följde inte temat med
- Testat `PYTHONPATH=/app/backend` i backend-dockerfilen: servern startar även utan raden, eftersom `uv sync` installerar backend-paketet i containerns .venv så jag tog bort den raden.

#### Information:
- dockerfiles/backend.dockerfile, dockerfiles/frontend.dockerfile, docker-compose.yaml, .dockerignore
- Köra: `docker compose up --build` från repo-roten, öppna http://localhost:8501
- Testat:
    - varje image för sig med `docker build` och `docker run`
    - med compose: frågan "Får jag dra av resor till jobbet?" gav svar med källa 26 § och länk, och 15 000 kr från 2 §
    - temat syns i containern (grön bakgrund, rundade knappar)

#### Todo:
- Logfire svarar 401 när systemprompten hämtas om .env saknar en giltig `LOGFIRE_API_KEY` för gruppens projekt. Då används `DEFAULT_SYSTEM_PROMPT` i stället för production-prompten. Gäller både lokalt och i Docker
- `image:` i compose sätts när vi pushar till Azure (#33)
- Automatiskt test av containrarna i GitHub Actions hör till #35 (se `docker-test` i ragbit_cicd_yt/.github/workflows/ci.yaml)

---

### 3/12 - Prompt, llm judge, evals, eval_models och cases

#### Medverkande: Miranda, Lisa, Rickard

#### Beskrivning: 
- skapat llm judges för (i backend/src/backend/llm_judges.py):
*Note: delat upp dem för olika syften så att inte alla kollar alla cases*
    - språk-kontroll (language_judge)
    - orelaterade frågor (abstain_judge)
    - språk-ton (tone_judge)
- cases.py: skapat olika cases för att testa hur llm judge svarar
- eval_models.py: dataclass för att kontrollera paragraf
- evals.py: för att köra testerna

- Skapat en ny prompt (se v. 5) där den ska svara sarkastiskt och drygt (Djävulens advokat)

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- evals.py
- llm_judge.py
- eval_models.py
- cases.py

#### Todo: (om det är något särskilt som ska göras härnäst. Antingen att ta vid/granska eller göra för att vara up to date)
- Fortsätta testa och utveckla llm-judges och prompt för ännu bättre/roligare resultat

--- 

### 07/12 - Uppdatera llm judge, evals och cases, CI setup + workflow, CD (i .gitignore just nu), README, städad

#### Medverkande: Lisa, Miranda och Rickard

#### Beskrivning: 
##### LLM judge:
    - tog bort tone_judge (bestämde att vi vill att den ska svara trevligt)
    - uppdaterade llm_judge, evals och cases
    - testat med prompt v.4 på evals och i logfire
    - uppdaterade default prompten till v 4

##### CI - workflow 
    - Installera ruff
    - Fixat pyproject.toml i root och lagt till  .pre-commit-config.yaml
    - Satt upp workflow/ci.yaml 
    - Testat lint -> evals_tests -> docker-test 
    - mergat 

##### Azure
    - skapat infra folder
    - lagt till credentials
    - lagt till secrets i github

#### CD
    - skapat cd.yaml men ignorerat den tills vi kan göra klart i github

#### README och städat
    - Uppdaterat readme.md - behöver ännu läggas till och ändras (namn och oneliner iaf)
    - städat bort tester och utkommenterade rader som vi ej använder
    - lagt till kommentarer i koden, och ändrat till engelska på vissa 

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- backend/src/backend/llm_judge.py / evals.py / cases.py / rag.py 

#### Todo: (om det är något särskilt som ska göras härnäst. Antingen att ta vid/granska eller göra för att vara up to date)

0. Inför cd.yaml:
- Container App-miljön är "express": juai-api får INTE ha managed identity. Registret loggar in med Secrets (admin user). Guidens steg 1–2 för backend gäller inte
- juai-api är omskapad med terraform apply -replace, så kör inte terraform apply igen utan att stämma av
- I cd.yaml: containerAppName: juai-api, resourceGroup: rg-juai (lärarens har ragbit-namn)
- Frontend hämtar själv nya images från ACR (DOCKER_ENABLE_CI), web appen använder managed identity + AcrPull

1. Protect branch: 
- Settings → Branches (eller Rules) → skydda main och kräv att CI går igenom.

2. Efter pull, nya dev-beroenden (ruff, pre-commit):

```bash
uv sync --all-packages
```
3. Klart i Azure för CD: federated credential (id-juai-github, main), Contributor på rg-juai, alla CD-secrets i GitHub

4. Kom på ett coolt namn till projektet och en one liner!!!

---

### 7/12 - Branch protection och prompttest av v4

#### Medverkande: Alex

#### Beskrivning:
- Lagt in en ruleset på main: merge kräver PR, en granskning och att `lint`, `evals-tests` och `docker-test` är gröna
- Testat prompt v4 och v2 med samma 14 frågor. Båda fick 11 rätt, 2 delvis och 1 fel, men på olika frågor. Om vi gör ännu en promptversion får vi lägga in att belopp per km får inte skrivas om till mil, 5 000 kr-gränsen i 2 § för övriga utgifter, och kolla 8 § när frågan gäller var tjänstestället är.
    - Om "per mil": jag fick 2 kr 50 öre per mil på en fråga om transport, men rätt (per km) när jag testade fyra gånger till. Felet är alltså inte borta, det händer bara ibland. Modellen väljer ett ord i taget, och "kronor per mil" är vanligt på svenska, så ibland vinner "mil" fast det står kilometer i lagen. Det blir tio gånger fel belopp. Förslag: en konkret mening i nästa prompt ("byt aldrig kilometer mot mil") och ett case i evals som ger FAIL om svaret innehåller "per mil"
- Lagt till mellanslag som saknades i `DEFAULT_SYSTEM_PROMPT`
- Nytt skript, `run_prompt_tests.py`, som kör alla 14 frågor på en gång och sparar svaren i `docs/` så att vi enkelt kan jämföra prompt versioner med varandra


---

### 7/12 - Historik i chatten (#74)

#### Medverkande: Alex

#### Beskrivning:
- Nu minns boten de tre senaste frågorna och svaren, så följdfrågor som "Hur räknas det ut?" funkar
- Historiken sparas i frontend. Då behöver backend inte spara något, och det funkar även om Azure startar om containern
- `POST /JUAI/ask` tar emot ett nytt fält, `history`, med roll och text. Det är valfritt, så anrop med bara `prompt` funkar som förut
- Backend gör om historiken till pydantic-ais meddelanden och skickar dem till agenten med `message_history`. Systemprompten från Logfire följer med varje gång, även med historik
- Högst 6 meddelanden och 2000 tecken per text, och rollen får bara vara `user` eller `assistant`. Annars svarar backend 422, så ingen kan skicka in en egen systemprompt eller jättelånga texter
- Frågor som fick fel eller stoppades av gränsen skickas inte med, de har ju inget svar. Källraden skickas inte heller
- Testat: följdfråga med och utan historik, töm chatten, fråga utanför 12 kap. efter en vanlig fråga och gränsen på 5 frågor. Ruff är grön. Evals påverkas inte, de kör agenten direkt utan historik


--- 

### 8/12 - LLM judge för metric, Prompt v4 ändrad och vector DB  

#### Medverkande: Lisa, Miranda, Rickard 

#### Beskrivning:

- **La till en metric_judge i llm_judge:**
    - checkar att om metrics (km eller mil) finns in paragrafen ska detta inte konverteras eller ändras. 

- **Prompt v4 (production)**
    - adderade en rad om att agenten inte ska byta ut eller konvertera metric (km och mil) 

- **vector_db**
    - denna är nu pushad till repot då det krävs 
    - *manifest och vector_db är borttaget ur .gitignore samt cd.yaml

- **Evals.py**
    - körde evals.py för att se att alla checkar gått igenom (100%)

- **cases.py**
    - Adderade den nya metric_judge på in scoop caset

- **app.py**
    - Vi la även till en mening om att agenten inte är en juridsik rådgivare. 
    - Logo höst upp med one liner 

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil

- .gitignore 
- llm_judges 
- evals.py 
- app.py 


#### Todo: 

**Ändra prompten i logfire**
- lägg till v4 som nu är ändrad i logfire (finns i dokumentet om prompts)


**Vector_db**
```bash 
-- 1. 
git pull origin main

-- 2. 
-- detta är för att vector_db ska bli exakt likadan som hos alla andra (den commitade) 
-- risken finns att detta ligger cashat annars på egna datorer

git clean -fd backend/src/vector_db/
git restore backend/src/vector_db/
```

### Datum 8/12- CD verifierad, prompt v5 testad

#### Medverkande: Rickard, Lisa och Miranda


#### Beskrivning:

- **CD körs nu på riktigt**
    - cd.yaml är inte längre i .gitignore och kör vid varje merge till main: bygger images, pushar till ACR (juaietzjlw) och deployar backend till juai-api
    - Verifierat: CD grön, ny tagg i ACR, ny revision av juai-api och appen svarar i Azure
    - CD-körningarna före kl 11:37 byggdes innan manifest-filerna låg i repot, så de imagesen hade en ofullständig databas. Körningen efter #96 är den första som är hel
- **Frontend uppdateras inte automatiskt**
    - cd.yaml pushar frontend:latest men startar inte om web appen. DOCKER_ENABLE_CI kräver en webhook i ACR som Terraform inte skapar
    - Tills vidare: starta om juai-webapp-etzjlw i portalen efter merge
- **GitGuardian-larm**
    - Mejl om "Generic Database Assignment" i cactus-commits/JUAI. Gäller troligen terraform.tfstate från 7/12 som finns kvar i historiken
    - Redan åtgärdat 7/12: ACR-lösenorden regenererade, publish profile för web appen återställd, REGISTRY_PASSWORD uppdaterad. Lösenorden i historiken fungerar inte längre
- **Prompt v5 testad (staging) - se prompt_tests.md**
    - v4 + tre regler: beloppsgräns i 2 §, utgå från paragrafen som definierar ett begrepp, säg om en paragraf är upphävd
    - Körd fyra gånger med run_prompt_tests.py: 12, 12, 12 och 13 av 14. Resultat och tabell i docs/prompt_tests.md
    - Fråga 5 (5 000 kr) löst alla fyra gångerna. 23 § hittas aldrig, eftersom vektorsökningen inte matchar paragrafnummer

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil

- .github/workflows/cd.yaml
- docs/prompt_tests.md (v5)
- Azure Portal: juai-webapp-etzjlw (omstart), juaietzjlw (ACR)

#### Todo: (om det är något särskilt som ska göras härnäst. Antingen att ta vid/granska eller göra för att vara up to date)

#### Todo:
- Beslut i gruppen: ska v5 få production? Production-labeln ligger i Rickards Logfire-projekt, som Azure-appen läser från, så en flytt ändrar live-appen. Testa demofrågorna i Azure efteråt
- Omstart av web appen i cd.yaml (az webapp restart) eller Continuous deployment i Deployment Center
- 23 §: sökning på paragrafnummer i paragraph_search, eller förklara begränsningen i presentationen
- Testa en ny promptversion: ge den labeln staging i Logfire, lägg PROMPT_LABEL=staging i din lokala .env, kör run_prompt_tests.py, ta bort raden efteråt

### 8/12 - Presentationen: ändringar i Alex version

#### Medverkande: Lisa, Miranda, Rickard

#### Beskrivning:
Vi utgick från Alex presentation (16 slides) och gjorde en version på 10 slides.
För att hålla 10–15 minuter / kanske för mycket kod för publiken? 

**Kvar som förut:** titel, räck upp handen, Möt Sara, demofrågorna, frågans resa, frågan blir siffror, versionerna mot samma facit, en AI som rättar en AI, Sara fick sitt svar.

**Borttaget:**
- En paragraf = en chunk (parsing-koden)
- Agenten letar själv
- Allt går inte att lösa i prompten (2 §-koden)
- Modellen får inte hitta på länkar
- 10× (mil/km)
- Från laptop till molnet: för lik "Frågans resa" (slide 5)
- Fyra lärdomar

**Nytt:**
- Slide om Logfire: promptversioner och evals
- Riktig länk till appen på sista sliden (juai-webapp-etzjlw.azurewebsites.net)

#### Information:
- Det är lätt att lägga tillbaka en slide om vi saknar något vid genomkörningen

#### Todo:
- Slide 7 (versionerna): v2 och v4 fick båda 11/14 i samma test, och v5 är testad idag (12–13/14). Uppdatera siffrorna
- Diskutera tillsammans alla fyra om presentationen
