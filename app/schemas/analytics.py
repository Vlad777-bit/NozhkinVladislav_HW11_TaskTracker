from pydantic import BaseModel


class AnalyticsSummary(BaseModel):
    total_tasks: int
    status_counts: dict[str, int]
    done_tasks: int
    completion_rate: float  # 0..1
    overdue_tasks: int
    due_today: int
