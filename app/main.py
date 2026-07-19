from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from app.database.connection import engine
from app.services.llm_service import get_llm
from app.database.schema_loader import SchemaLoader
from app.services.sql_generator import SQLGenerator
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


@app.get("/schema")
def schema():

    loader = SchemaLoader()

    return {
        "schema": loader.get_schema_text()
    }



@app.post("/generate-sql")
def generate_sql(request: SQLRequest):

    loader = SchemaLoader()
    schema = loader.get_schema_text()

    generator = SQLGenerator()

    sql = generator.generate(
        schema=schema,
        question=request.question,
    )

    return {
        "sql": sql
    }