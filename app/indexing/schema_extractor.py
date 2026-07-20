from sqlalchemy import inspect

from app.database.connection import engine


class SchemaExtractor:

    def __init__(self):
        self.inspector = inspect(engine)

    def extract(self):
        """
        Extract schema metadata for all tables.
        """
        schema = []

        tables = self.inspector.get_table_names()

        for table in tables:
            columns = self.inspector.get_columns(table)
            pk = self.inspector.get_pk_constraint(table)
            foreign_keys = self.inspector.get_foreign_keys(table)

            schema.append(
                {
                    "id": table,
                    "columns": [
                        column["name"]
                        for column in columns
                    ],
                    "primary_key": pk.get("constrained_columns", []),
                    "foreign_keys": [
                        {
                            "column": ",".join(fk["constrained_columns"]),
                            "references": (
                                f'{fk["referred_table"]}.'
                                f'{",".join(fk["referred_columns"])}'
                            )
                        }
                        for fk in foreign_keys
                    ],
                }
            )

        return schema

    def to_search_documents(self):
        """
        Convert schema metadata into documents suitable for
        Azure AI Search indexing.
        """
        documents = []

        for table in self.extract():

            columns = "\n".join(table["columns"])

            primary_keys = (
                "\n".join(table["primary_key"])
                if table["primary_key"]
                else "None"
            )

            if table["foreign_keys"]:
                foreign_keys = "\n".join(
                    f"{fk['column']} -> {fk['references']}"
                    for fk in table["foreign_keys"]
                )
            else:
                foreign_keys = "None"

            schema_text = f"""Table: {table['id']}

Columns:
{columns}

Primary Keys:
{primary_keys}

Foreign Keys:
{foreign_keys}
"""

            documents.append(
                {
                    "id": table["id"],
                    "schema_text": schema_text,
                }
            )

        return documents