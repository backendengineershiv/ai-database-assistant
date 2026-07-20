from sqlalchemy import inspect

from app.database.connection import engine


class SchemaLoader:

    def __init__(self):
        self.inspector = inspect(engine)

    def get_schema_for_tables(self, tables: list[str]) -> str:

        schema = []

        for table in tables:

            columns = self.inspector.get_columns(table)
            pk = self.inspector.get_pk_constraint(table)
            fks = self.inspector.get_foreign_keys(table)

            column_text = "\n".join(
                column["name"]
                for column in columns
            )

            pk_text = (
                "\n".join(pk.get("constrained_columns", []))
                or "None"
            )

            if fks:
                fk_text = "\n".join(
                    f"{','.join(fk['constrained_columns'])}"
                    f" -> "
                    f"{fk['referred_table']}."
                    f"{','.join(fk['referred_columns'])}"
                    for fk in fks
                )
            else:
                fk_text = "None"

            schema.append(
                f"""
Table: {table}

Columns:
{column_text}

Primary Keys:
{pk_text}

Foreign Keys:
{fk_text}
"""
            )

        return "\n".join(schema)