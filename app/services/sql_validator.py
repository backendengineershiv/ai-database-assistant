import re


class SQLValidator:

    ALLOWED = [
        "SELECT",
        "WITH",
    ]

    FORBIDDEN = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "TRUNCATE",
        "CREATE",
        "GRANT",
        "REVOKE",
    ]

    def validate(self, sql: str):

        # Remove markdown code fences
        sql = sql.replace("```sql", "").replace("```", "").strip()

        # Remove SQL comments
        sql = re.sub(r"--.*?$", "", sql, flags=re.MULTILINE)
        sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)

        # Normalize whitespace
        sql = re.sub(r"\s+", " ", sql).strip()

        # Check for forbidden SQL statements
        for keyword in self.FORBIDDEN:
            if re.search(rf"\b{keyword}\b", sql, re.IGNORECASE):
                raise ValueError(
                    f"{keyword} statements are not allowed."
                )

        # Ensure the query starts with SELECT or WITH
        if not re.match(r"^(SELECT|WITH)\b", sql, re.IGNORECASE):
            raise ValueError(
                "Only SELECT and WITH queries are allowed."
            )

        return True