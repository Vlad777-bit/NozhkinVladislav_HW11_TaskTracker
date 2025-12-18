from __future__ import annotations

from datetime import date
from io import BytesIO

import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task
from app.models.task import TaskStatus


async def fetch_tasks_df(session: AsyncSession, user_id) -> pd.DataFrame:
    res = await session.execute(select(Task).where(Task.user_id == user_id))
    tasks = list(res.scalars().all())

    rows = []
    for t in tasks:
        rows.append(
            {
                "status": t.status.value if hasattr(t.status, "value") else str(t.status),
                "due_date": t.due_date,
                "created_at": t.created_at,
            }
        )

    return pd.DataFrame(rows)


def build_summary(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "total_tasks": 0,
            "status_counts": {},
            "done_tasks": 0,
            "completion_rate": 0.0,
            "overdue_tasks": 0,
            "due_today": 0,
        }

    total = int(len(df))
    status_counts = df["status"].value_counts().to_dict()

    done_tasks = int(status_counts.get(TaskStatus.DONE.value, 0))
    completion_rate = done_tasks / total if total else 0.0

    today = date.today()
    # due_date может быть None
    due = df["due_date"].dropna()
    overdue_tasks = int((due < today).sum())
    due_today = int((due == today).sum())

    return {
        "total_tasks": total,
        "status_counts": {str(k): int(v) for k, v in status_counts.items()},
        "done_tasks": done_tasks,
        "completion_rate": float(completion_rate),
        "overdue_tasks": overdue_tasks,
        "due_today": due_today,
    }


def build_status_plot_png(df: pd.DataFrame) -> bytes:
    # Важно для серверов без GUI
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if df.empty:
        counts = pd.Series(dtype=int)
    else:
        counts = df["status"].value_counts()

    fig, ax = plt.subplots(figsize=(6, 4))
    if len(counts) == 0:
        ax.text(0.5, 0.5, "No tasks", ha="center", va="center")
        ax.set_axis_off()
    else:
        counts.plot(kind="bar", ax=ax)
        ax.set_title("Tasks by status")
        ax.set_xlabel("status")
        ax.set_ylabel("count")
        fig.tight_layout()

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return buf.getvalue()
