from contextlib import asynccontextmanager

from fastapi import FastAPI
import uvicorn

from app.database import engine
from app.database.elasticsearch import init_elasticsearch, close_elasticsearch
from app.routers import router


@asynccontextmanager
async def lifespan(fastapi_app: FastAPI):
    await init_elasticsearch()
    yield
    await close_elasticsearch()
    await engine.dispose()


app = FastAPI(title="Test document search", lifespan=lifespan)
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
