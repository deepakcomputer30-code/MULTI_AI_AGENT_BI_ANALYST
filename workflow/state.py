
from typing import TypedDict, Any


class BusinessState(TypedDict, total=False):

    # User request
    user_request: str

    # Dataset location
    file_path: str

    # Supervisor output
    execution_plan: str

    # Agent outputs
    data_profile: dict[str, Any]
    sql_result: dict[str, Any]
    business_metrics: dict[str, Any]
    visualization_result: dict[str, Any]
    final_report: dict[str, Any]

    # Workflow tracking
    completed_agents: list[str]
    errors: list[str]
