from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[{settings.APP_NAME}] Connecting to PostgreSQL...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print(f"[{settings.APP_NAME}] PostgreSQL connected!")

    yield

    print(f"[{settings.APP_NAME}] Closing PostgreSQL pool...")
    await engine.dispose()


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)


@app.get("/health", tags=["System"])
async def health_check(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT version();"))
    pg_version = result.scalar_one()
    return {
        "status": "healthy",
        "database": "PostgreSQL connected",
        "pg_version": pg_version,
    }