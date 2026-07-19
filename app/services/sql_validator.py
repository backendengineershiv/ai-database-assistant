import re


class SQLValidator:

    BLOCKED_KEYWORDS = [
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

    @classmethod
    def validate(cls, sql: str):

        sql_upper = sql.upper()

        for keyword in cls.BLOCKED_KEYWORDS:
            if re.search(rf"\b{keyword}\b", sql_upper):
                raise ValueError(
                    f"{keyword} statements are not allowed."
                )

        if not sql_upper.strip().startswith("SELECT"):
            raise ValueError(
                "Only SELECT statements are allowed."
            )

        return True