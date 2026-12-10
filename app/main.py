import uuid
from fastapi import FastAPI, Depends, Request, Response
from fastapi.responses import JSONResponse
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import get_session, engine
from app.api.v1.router import router
from app.core.correlation import correlation_id

CORRELATION_HEADER = "X-Correlation-ID"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(router=router, prefix="/api/v1")


def _resolve_correlation_id(incoming: str | None) -> str:
    if incoming is not None:
        try:
            return str(uuid.UUID(incoming))
        except ValueError:
            pass

    return str(uuid.uuid4())


@app.middleware("http")
async def correlation_id_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:

    cid = _resolve_correlation_id(request.headers.get(CORRELATION_HEADER))
    token = correlation_id.set(cid)

    try:
        response = await call_next(request)
    finally:
        correlation_id.reset(token)

    response.headers[CORRELATION_HEADER] = cid

    return response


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
