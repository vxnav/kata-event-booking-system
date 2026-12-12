# helper for the startup code
from contextlib import asynccontextmanager
# helps add extra information to a label
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

# Imported for its side effect: it registers the tables that startup creates.
from app import models  # noqa: F401
from app.database import Base, engine, get_db
from app.routers import events


@asynccontextmanager
# describes the app's life, i.e, what to do when it starts or stops
async def lifespan(app: FastAPI):
    # Models must be imported before this line for their tables to be created.
    Base.metadata.create_all(bind=engine)
    # function pauses as long as the app is running
    yield


app = FastAPI(title="Event Booking API", lifespan=lifespan)
app.include_router(events.router)


@app.get("/health")
# function says what it needs and fastapi provide it using dependency injection
def health_check(db: Annotated[Session, Depends(get_db)]):
    # asks db to give the number 1
    # if db answers, connection works
    # else line crashes and visitor gets an error
    db.execute(text("SELECT 1"))
    # when the function finishes, fastapi goes back to get_db
    return {"status": "ok", "database": "connected"}

