from fastapi import FastAPI

from app.routers.analytics import router as analytics_router
from app.routers.auth import router as auth_router
from app.routers.health import router as health_router
from app.routers.tasks import router as tasks_router
from app.routers.users import router as users_router



def create_app() -> FastAPI:
    app = FastAPI(title="TaskTracker API", version="0.1.0")

    app.include_router(health_router, tags=["health"])
    app.include_router(auth_router, tags=["auth"])
    app.include_router(users_router, tags=["users"])
    app.include_router(tasks_router, tags=["tasks"])
    app.include_router(analytics_router, tags=["analytics"])

    return app


app = create_app()
