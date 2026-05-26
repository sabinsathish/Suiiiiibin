from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from config import CORS_ORIGINS, RECORDINGS_DIR
from database import init_db
from seed import seed_database
from websocket_manager import manager
from routes import auth, asha, calls, webhooks, asterisk


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_database()
    yield


app = FastAPI(
    title="Health Seva – ASHA Emergency Call Routing",
    description="Emergency Call Routing Module for rural healthcare",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(asha.router)
app.include_router(calls.router)
app.include_router(webhooks.router)
app.include_router(asterisk.router)

app.mount("/recordings", StaticFiles(directory=str(RECORDINGS_DIR)), name="recordings")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text('{"type":"pong"}')
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.get("/health")
def health():
    from telephony import is_telephony_configured
    from config import TELEPHONY_PROVIDER, FASTAPI_URL, EMERGENCY_EXTENSION
    return {
        "status": "ok",
        "service": "Health Seva – ASHA Emergency Call Routing",
        "telephony_configured": is_telephony_configured(),
        "provider": TELEPHONY_PROVIDER,
        "backend_url": FASTAPI_URL,
        "ivr_extension": EMERGENCY_EXTENSION,
        "integration": "Docker Asterisk PBX + SIP + Multilingual IVR",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
