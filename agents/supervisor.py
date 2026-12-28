
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Initialize Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = os.getenv("GROQ_MODEL")


def supervisor_agent(user_request: str):

    """
    Supervisor Agent:
    Understands user requests and decides
    which specialized agents are required.
    """

    system_prompt = """
    You are the Supervisor AI Agent
    of a Business Intelligence system.

    Your responsibility is to analyze
    the user's request and delegate tasks.

    Available agents:

    1. Data Analyst Agent:
       Cleans and understands datasets.

    2. SQL Agent:
       Generates SQL queries.

    3. Business Intelligence Agent:
       Calculates KPIs and identifies trends.

    4. Visualization Agent:
       Creates charts and graphs.

    5. Report Writer Agent:
       Generates business reports.

    Read the user's request and explain:

    1. What the user wants.
    2. Which agents are required.
    3. What tasks each agent should perform.
    4. The recommended execution order.

    Do not claim that agents have executed.
    You are only planning the workflow.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_request
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


if __name__ == "__main__":

    request = """
    Analyze my sales data.

    Find total revenue, profit,
    top-performing products and
    monthly sales trends.

    Generate charts and a business report.
    """

    result = supervisor_agent(request)

    print("\n===== SUPERVISOR AGENT =====\n")
    print(result)
