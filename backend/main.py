#main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import users, timetable,weather,news,calender,chatbot_routes,adjustment_routes,settings,habits
from .routers import reminders
from .routers import settings

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:8080"] if you want to restrict it
    allow_credentials=True,
    allow_methods=["*"],  # <-- THIS lets OPTIONS pass
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(timetable.router)
app.include_router(weather.router)
app.include_router(news.router)
app.include_router(calender.router)
app.include_router(chatbot_routes.router)
app.include_router(adjustment_routes.router)
app.include_router(settings.router)
app.include_router(habits.router)
app.include_router(reminders.router)
app.include_router(settings.router)

@app.get("/")
def root():
    return {"message": "FastAPI backend running"}
