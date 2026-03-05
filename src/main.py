from fastapi import FastAPI

from src.routes import auth, todos, users

app = FastAPI(
    title="To do list API",
    description="Uma API bem desenvolvida para um projeto simples: lista de tarefas",
    version="1.0.0",
)
app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(users.router)


@app.get("/")
async def root():
    return {"msg": "Hello, World!"}
