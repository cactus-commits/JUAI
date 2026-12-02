from pathlib import Path

DATA_PATH = Path(__file__).parents[1] / "scrape" / "data" / "raw"
VECTOR_DB_PATH = Path(__file__).parents[1] / "vector_db"

# The law on riksdagen.se. Each paragraph has an anchor like #K12P26 or #K12P6a
LAW_URL = (
    "https://www.riksdagen.se/sv/dokument-och-lagar/dokument/"
    "svensk-forfattningssamling/inkomstskattelag-19991229_sfs-1999-1229/"
)
