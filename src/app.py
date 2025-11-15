from fastapi import FastAPI

# Minimal app: include existing routers so we can test the new Links API.
from src.routes import router


app = FastAPI()


app.include_router(router)


@app.get("/")
async def root():
    return {"message": "Link shortener service running"}
