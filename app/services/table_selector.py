from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate

from app.prompts.table_selector_prompt import TABLE_SELECTOR_PROMPT
from app.services.llm_service import get_llm


class TableSelector:

    def __init__(self):

        self.llm = get_llm()

        self.prompt = PromptTemplate(
            template=TABLE_SELECTOR_PROMPT,
            input_variables=[
                "tables",
                "question",
            ],
        )

        self.chain = (
            self.prompt
            | self.llm
            | JsonOutputParser()
        )

    def select_tables(self, tables, question):

        return self.chain.invoke(
            {
                "tables": "\n".join(tables),
                "question": question,
            }
        )