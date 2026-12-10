from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Models must be imported before this line for their tables to be created.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Event Booking API", lifespan=lifespan)


@app.get("/health")
def health_check(db: Annotated[Session, Depends(get_db)]):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
