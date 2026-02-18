from fastapi import FastAPI
from app.database import engine, Base
from app.routes import router

app = FastAPI(title="Product Service")

app.include_router(router)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
def health_check():
    return {"status": "Product Service Running"}
