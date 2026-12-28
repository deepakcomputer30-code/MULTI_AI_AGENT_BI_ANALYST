
import sqlite3
import pandas as pd

from pathlib import Path
from groq import Groq
from agents.groq_config import get_groq_client, GROQ_MODEL

# Initialize Groq using the shared configuration
client = get_groq_client()
MODEL = GROQ_MODEL

DATA_PATH = Path("data/sample_sales.csv")
DB_PATH = Path("data/sales.db")




def create_database(file_path=None):

    """Load the selected CSV into SQLite."""

    source = Path(file_path) if file_path else DATA_PATH

    df = pd.read_csv(source)

    connection = sqlite3.connect(DB_PATH)

    df.to_sql(
        "sales",
        connection,
        if_exists="replace",
        index=False
    )

    connection.close()

    print("Database created successfully!")


def get_schema():

    """Get database table structure."""

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(sales)")

    columns = cursor.fetchall()

    connection.close()

    schema = "\n".join(
        [f"{column[1]} ({column[2]})" for column in columns]
    )

    return schema


def generate_sql(user_question):

    """Generate SQL using Groq AI."""

    schema = get_schema()

    prompt = f"""
    You are an expert SQL developer.

    Database table: sales

    Table schema:
    {schema}

    Generate one SQLite SELECT query
    to answer the user's question.

    Rules:
    - Use only the sales table.
    - Generate only SELECT or WITH queries.
    - Do not generate INSERT, UPDATE or DELETE.
    - Do not use DROP, ALTER or CREATE.
    - Return only SQL without markdown.

    User question:
    {user_question}
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    sql_query = response.choices[0].message.content.strip()

    # Remove possible Markdown formatting
    sql_query = sql_query.replace("```sql", "")
    sql_query = sql_query.replace("```", "").strip()

    return sql_query


def execute_sql(sql_query):

    """Execute read-only SQL queries."""

    normalized = sql_query.lstrip().upper()

    if not (
        normalized.startswith("SELECT ")
        or normalized.startswith("WITH ")
    ):
        raise ValueError("Only SELECT queries are allowed.")

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA query_only = ON")

        result = pd.read_sql_query(
            sql_query,
            connection
        )

        return result

    finally:
        connection.close()


def sql_agent(user_question):

    """Main SQL Agent workflow."""

    print("\n===== SQL AGENT =====")

    sql_query = generate_sql(user_question)

    print("\nGenerated SQL Query:")
    print(sql_query)

    result = execute_sql(sql_query)

    print("\n===== SQL RESULT =====")
    print(result.to_string(index=False))

    return {
        "sql_query": sql_query,
        "result": result.to_dict(orient="records")
    }


if __name__ == "__main__":

    create_database()

    question = "Calculate total sales revenue."
    question = "Find the highest selling product by quantity."
    question = "Calculate revenue by region."
    question = "Find monthly sales revenue."

    output = sql_agent(question)

    print("\nSQL Agent completed successfully!")
