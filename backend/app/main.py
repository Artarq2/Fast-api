from contextlib import asynccontextmanager
from datetime import datetime, timezone

import asyncpg
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from .config import get_settings
from .database import engine
from .schemas import DatabaseStatus, Dependencies, ErrorResponse, StatusResponse

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="API para consultar o estado e as conexões do PostgreSQL.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/", tags=["meta"])
async def get_api_information() -> dict[str, str]:
    return {
        "message": "FastAPI Status Monitor está funcionando",
        "status_url": "/api/v1/status",
        "docs_url": "/docs",
        "frontend_url": "http://localhost:3000",
    }


@app.api_route(
    "/api/v1/status",
    methods=["POST", "PUT", "PATCH", "DELETE", "HEAD"],
    include_in_schema=False,
)
async def status_method_not_allowed() -> JSONResponse:
    return JSONResponse(
        status_code=405,
        content={"error": "Method not allowed"},
        headers={"Allow": "GET"},
    )


@app.get(
    "/status",
    response_model=StatusResponse,
    responses={503: {"model": ErrorResponse}},
    include_in_schema=False,
)
@app.get(
    "/api/v1/status",
    response_model=StatusResponse,
    responses={503: {"model": ErrorResponse}},
    tags=["health"],
)
async def get_status() -> StatusResponse | JSONResponse:
    update_at = datetime.now(timezone.utc)

    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text(
                    """
                    SELECT
                        'healthy'::text AS status,
                        current_setting('server_version') AS database_version,
                        current_setting('max_connections')::int AS max_connections,
                        (
                            SELECT count(*)::int
                            FROM pg_stat_activity
                            WHERE datname = current_database()
                        ) AS open_connections
                    """
                )
            )
            row = result.mappings().one()
    except (SQLAlchemyError, asyncpg.PostgresError, OSError):
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "update_at": update_at.isoformat().replace("+00:00", "Z"),
                "dependencies": {"database": {"status": "unhealthy"}},
            },
        )

    return StatusResponse(
        update_at=update_at,
        dependencies=Dependencies(
            database=DatabaseStatus(
                status=row["status"],
                database_version=row["database_version"],
                max_connections=row["max_connections"],
                open_connections=row["open_connections"],
            )
        ),
    )
