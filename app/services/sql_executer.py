from sqlalchemy import text

from app.database.connection import engine


class SQLExecutor:

    def execute(self, sql: str):

        with engine.connect() as conn:

            result = conn.execute(text(sql))

            rows = result.fetchall()

            columns = result.keys()

        return [
            dict(zip(columns, row))
            for row in rows
        ]