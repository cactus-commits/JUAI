from pathlib import Path

import lancedb
from backend.constants import DATA_PATH, VECTOR_DB_PATH
from backend.data_models import Paragraph
from backend.parsing import chunk_chapter

TABLE_NAME = "paragraphs"


def setup_vector_db(path):
    # Opens or creates the database and makes sure that the table exists
    vector_db = lancedb.connect(uri=path)
    vector_db.create_table(TABLE_NAME, schema=Paragraph, mode="overwrite")
    return vector_db


# Adds paragraphs
def ingest_paragraphs(table) -> None:
    md_text = Path(DATA_PATH, "kap12.md").read_text(encoding="utf-8")
    paragraphs = chunk_chapter(md_text)
    table.add(paragraphs)


if __name__ == "__main__":
    vector_db = setup_vector_db(VECTOR_DB_PATH)
    table = vector_db[TABLE_NAME]
    ingest_paragraphs(table)
    print(vector_db, table)

