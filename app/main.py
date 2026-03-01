# app/main.py
# Entry point for the FastAPI application, initializing routes and middleware.
from fastapi import FastAPI
from app.api.websocket.gateway import websocket_router
from app.api.websocket.agentic_gateway import agentic_router
from app.api.routes.trips import trips_router
from app.api.routes.flights import flights_router
from app.api.routes.hotels import hotels_router
from app.api.routes.rides import rides_router

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Zoop AI Travel Assistant")

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(websocket_router)
app.include_router(agentic_router)
app.include_router(trips_router)
app.include_router(flights_router)
app.include_router(hotels_router)
app.include_router(rides_router)

@app.get("/")
async def health():
    return {"status": "ok"}
