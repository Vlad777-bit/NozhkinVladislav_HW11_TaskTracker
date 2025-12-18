from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models import User
from app.schemas.analytics import AnalyticsSummary
from app.services.analytics import build_status_plot_png, build_summary, fetch_tasks_df
from app.services.deps import get_current_user

router = APIRouter(prefix="/analytics")


@router.get("/summary", response_model=AnalyticsSummary)
async def analytics_summary(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> AnalyticsSummary:
    df = await fetch_tasks_df(session, current_user.id)
    summary = build_summary(df)
    return AnalyticsSummary(**summary)


@router.get("/status-plot.png")
async def analytics_status_plot(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> Response:
    df = await fetch_tasks_df(session, current_user.id)
    png_bytes = build_status_plot_png(df)
    return Response(content=png_bytes, media_type="image/png")
