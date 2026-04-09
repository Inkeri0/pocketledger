from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import expenses, categories, summaries
from app.adapters.whatsapp import router as whatsapp_router

app = FastAPI(
    title="PocketLedger",
    description="AI-powered personal bookkeeping assistant",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(expenses.router)
app.include_router(categories.router)
app.include_router(summaries.router)
app.include_router(whatsapp_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
