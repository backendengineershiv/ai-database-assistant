from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from app.database.connection import engine
from app.services.llm_service import get_llm
from app.database.schema_loader import SchemaLoader
from app.services.sql_generator import SQLGenerator
from app.services.sql_validator import SQLValidator
from app.services.sql_executer import SQLExecutor
from app.models.request import SQLRequest



app = FastAPI(title="DBTalk AI")


@app.get("/")
def health():
    return {"status": "running"}


@app.get("/db-test")
def db_test():
    with engine.connect() as conn:
        version = conn.execute(text("SELECT version();")).scalar()

    return {
        "database": version
    }


@app.get("/ask")
def ask():
    try:
        llm = get_llm()
        response = llm.invoke("Reply with only the word SUCCESS")
        return {
            "response": getattr(response, "content", str(response))
        }
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Azure OpenAI request failed: {exc}") from exc
    

@app.get("/tables")
def tables():

    loader = SchemaLoader()

    return loader.get_tables()


def get_columns(self, table_name):

    return self.inspector.get_columns(table_name)


@app.get("/columns/{table}")
def columns(table: str):

    loader = SchemaLoader()

    return loader.get_columns(table)


def get_schema_text(self):

    schema = ""

    tables = self.inspector.get_table_names()

    for table in tables:

        schema += f"Table: {table}\n"

        columns = self.inspector.get_columns(table)

        schema += "Columns:\n"

        for column in columns:

            schema += (
                f"- {column['name']} "
                f"({column['type']})\n"
            )

        schema += "\n"

    return schema


# @app.get("/schema")
# def schema():

#     loader = SchemaLoader()

#     return {
#         "schema": loader.get_schema_text()
#     }

def clean_sql(sql: str):

    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "")

    return sql.strip()


@app.post("/generate-sql")
def generate_sql(request: SQLRequest):

    retriever = SchemaRetriever()
    loader = SchemaLoader()
    generator = SQLGenerator()
    validator = SQLValidator()
    executor = SQLExecutor()

    table_names = retriever.retrieve(request.question)

    schema = loader.get_schema_for_tables(table_names)

    sql = generator.generate(
        question=request.question,
        schema=schema,
    )

    sql = clean_sql(sql)

    validator.validate(sql)

    results = executor.execute(sql)

    return {
        "tables": table_names,
        "sql": sql,
        "results": results,
    }

from app.indexing.schema_extractor import SchemaExtractor


@app.get("/schema")
def schema():

    extractor = SchemaExtractor()

    return extractor.extract()


from app.services.embedding_service import EmbeddingService


@app.get("/embedding-test")
def embedding_test():

    embedding = EmbeddingService()

    vector = embedding.embed_text(
        "Table: tbl_user_master"
    )

    return {
        "dimensions": len(vector),
        "first_10_values": vector[:10]
    }

def list_indexes(self):

    if self.client is None:
        return []

    return [
        index.name
        for index in self.client.list_indexes()
    ]


from app.indexing.azure_search_indexer import AzureSearchIndexer


@app.get("/search-indexes")
def search_indexes():

    indexer = AzureSearchIndexer()

    return indexer.list_indexes()


@app.post("/create-search-index")
def create_search_index():
    AzureSearchIndexer().create_index()
    return {"message": "Index created successfully"}


from app.services.schema_retriever import SchemaRetriever


@app.get("/retrieve-schema")
def retrieve_schema(question: str):

    retriever = SchemaRetriever()

    return retriever.retrieve(question)