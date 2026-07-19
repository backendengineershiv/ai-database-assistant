from sqlalchemy import inspect

from app.database.connection import engine


class SchemaLoader:

    def __init__(self):
        self.inspector = inspect(engine)

    def get_tables(self):
        return self.inspector.get_table_names()

    def get_columns(self, table_name):
        return self.inspector.get_columns(table_name)

    def get_schema_text(self):
        schema = ""

        tables = self.inspector.get_table_names()

        for table in tables:
            schema += f"Table: {table}\n"

            columns = self.inspector.get_columns(table)

            schema += "Columns:\n"

            for column in columns:
                schema += f"- {column['name']} ({column['type']})\n"

            schema += "\n"

        return schema