from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from app.prompts.sql_prompt import SQL_GENERATION_PROMPT
from app.services.llm_service import get_llm


class SQLGenerator:

    def __init__(self):
        self.llm = get_llm()

        self.prompt = PromptTemplate(
            template=SQL_GENERATION_PROMPT,
            input_variables=[
                "schema",
                "question",
            ],
        )

        self.chain = (
            self.prompt
            | self.llm
            | StrOutputParser()
        )

    def generate(self, question: str, schema: str) -> str:
        """
        Generate SQL from a user question and the supplied schema.
        """

        return self.chain.invoke(
            {
                "question": question,
                "schema": schema,
            }
        ).strip()