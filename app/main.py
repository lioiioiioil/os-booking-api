from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import create_engine

from .database import Base
from .routes import router


def create_app(database_url: str = "sqlite:///./bookings.db") -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_engine(database_url, connect_args={"check_same_thread": False})
        try:
            Base.metadata.create_all(engine)
            app.state.engine = engine
            yield
        finally:
            engine.dispose()

    app = FastAPI(title="Restaurant Bookings API", lifespan=lifespan)
    app.include_router(router)
    return app


app = create_app()
