
from pathlib import Path

from langgraph.graph import StateGraph, START, END

from workflow.state import BusinessState

from agents.supervisor import supervisor_agent
from agents.data_agent import data_analyst_agent
from agents.sql_agent import create_database, sql_agent
from agents.bi_agent import business_intelligence_agent
from agents.visualization_agent import visualization_agent
from agents.report_agent import report_writer_agent


# Project dataset
DATA_FILE = "data/sample_sales.csv"


def supervisor_node(state: BusinessState):

    print("\n===== SUPERVISOR NODE =====")

    plan = supervisor_agent(
        state["user_request"]
    )

    print(plan)

    return {
        "execution_plan": plan,
        "completed_agents": ["Supervisor Agent"]
    }


def data_node(state: BusinessState):

    print("\n===== DATA ANALYST NODE =====")

    result = data_analyst_agent(
        state["file_path"]
    )

    completed = state.get("completed_agents", [])

    return {
        "data_profile": result,
        "completed_agents": completed + ["Data Analyst Agent"]
    }



def sql_node(state: BusinessState):

    print("\n===== SQL NODE =====")

    # Create database from the uploaded dataset
    create_database(state["file_path"])

    # Read the actual user question
    user_question = state["user_request"]

    # Generate and execute SQL for that question
    result = sql_agent(user_question)

    completed = state.get("completed_agents", [])

    return {
        "sql_result": result,
        "completed_agents": completed + ["SQL Agent"]
    }



def bi_node(state: BusinessState):

    print("\n===== BUSINESS INTELLIGENCE NODE =====")

    result = business_intelligence_agent(
        state["file_path"]
    )

    completed = state.get("completed_agents", [])

    return {
        "business_metrics": result,
        "completed_agents": completed + ["BI Agent"]
    }


def visualization_node(state: BusinessState):

    print("\n===== VISUALIZATION NODE =====")

    result = visualization_agent(
        state["file_path"]
    )

    completed = state.get("completed_agents", [])

    return {
        "visualization_result": result,
        "completed_agents": completed + ["Visualization Agent"]
    }


def report_node(state: BusinessState):

    print("\n===== REPORT WRITER NODE =====")

    result = report_writer_agent(
        state["file_path"]
    )

    completed = state.get("completed_agents", [])

    return {
        "final_report": result,
        "completed_agents": completed + ["Report Writer Agent"]
    }


# Create LangGraph workflow
workflow = StateGraph(BusinessState)


# Register nodes
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("data_analyst", data_node)
workflow.add_node("sql_agent", sql_node)
workflow.add_node("bi_agent", bi_node)
workflow.add_node("visualization", visualization_node)
workflow.add_node("report_writer", report_node)


# Connect nodes in execution order
workflow.add_edge(START, "supervisor")

workflow.add_edge("supervisor", "data_analyst")

workflow.add_edge("data_analyst", "sql_agent")

workflow.add_edge("sql_agent", "bi_agent")

workflow.add_edge("bi_agent", "visualization")

workflow.add_edge("visualization", "report_writer")

workflow.add_edge("report_writer", END)


# Compile workflow
multi_agent_app = workflow.compile()
def run_multi_agent_system(
    user_request: str,
    file_path: str = DATA_FILE
):     

    initial_state: BusinessState = {
        "user_request": user_request,
    "file_path": file_path,
        "completed_agents": [],
        "errors": []
    }

    print("\n====================================")
    print(" MULTI-AGENT BI SYSTEM STARTED")
    print("====================================")

    result = multi_agent_app.invoke(initial_state)

    print("\n====================================")
    print(" ALL AGENTS EXECUTED")
    print("====================================")

    print("\nCompleted Agents:")

    for agent in result["completed_agents"]:
        print(f"SUCCESS: {agent}")

    print("\nGenerated Reports:")

    print("reports/business_report.md")
    print("reports/revenue_by_product.html")
    print("reports/profit_by_product.html")
    print("reports/sales_by_region.html")
    print("reports/monthly_revenue.html")

    return result


if __name__ == "__main__":

    request = """
    Analyze my sales dataset.

    Calculate revenue, profit and profit margin.
    Identify the best-performing products.
    Analyze regional sales.
    Generate charts and a management report.
    """

    run_multi_agent_system(request)
