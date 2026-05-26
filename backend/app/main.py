from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, posts, groups, events, users, messages, comments
from app.database import engine, Base

app = FastAPI(title="Lyceum Social Network API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(groups.router)
app.include_router(events.router)
app.include_router(users.router)
app.include_router(messages.router)

@app.on_event("startup")
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ База данных готова")
    print("🚀 Сервер запущен на http://localhost:8001")
    print("📖 Документация: http://localhost:8001/docs")

@app.get("/")
async def root():
    return {"message": "Lyceum Social Network API is running!"}