from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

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

    def generate(self, schema, question):

        return self.chain.invoke(
            {
                "schema": schema,
                "question": question,
            }
        )