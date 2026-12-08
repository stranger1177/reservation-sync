from fastapi import FastAPI, Depends
from fastapi.responses import JSONResponse
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import get_session, engine
from app.api.v1.router import router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(router=router, prefix="/api/v1")


@app.get("/health")
async def health() -> dict[str, str]:

    return {"status": "ok"}


@app.get("/ready")
async def ready(session: AsyncSession = Depends(get_session)) -> JSONResponse:
    try:
        await session.execute(text("SELECT 1"))

    except (SQLAlchemyError, OSError):
        return JSONResponse(
            status_code=503, content={"status": "unavailable", "database": "down"}
        )

    return JSONResponse(status_code=200, content={"status": "ready"})
