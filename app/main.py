from fastapi import FastAPI

from app.database import engine, Base
from app.routers import users, notes

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(users.router)
app.include_router(notes.router)


@app.get("/about")
def about():

    return {
        "name": "Kishor Siva",
        "email": "kishorsiva7777@gmail.com",
        "my features": {
            "Pin Notes":
            "Allows users to pin important notes."
        }
    }