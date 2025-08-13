
from dotenv import load_dotenv

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq


load_dotenv()


llm = ChatGroq(model="llama-3.3-70b-versatile",temperature=0)

template = """
You are an expert SQL developer.
Given a natural language question and database schema, write an optimized SQL query in plain text.
ONLY return the text, no explanation.

Schema:
{schema}

Question:
{question}
"""

prompt = PromptTemplate.from_template(template)
output_parser = StrOutputParser()


sql_generator_chain = prompt | llm | output_parser


def generate_sql(natural_query: str, schema: str) -> str:
    return sql_generator_chain.invoke({"question": natural_query, "schema": schema})


