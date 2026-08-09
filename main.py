from fastapi import FastAPI
from source.api.routes.searchRoute import router as searchRouter
from source.api.routes.placeRoute import router as placeRouter
from source.api.routes.websocketRoute import router as websocketRouter
from source.config.database import init_db
from source.core.websocketManager import websocket_manager

app = FastAPI()
init_db()

app.include_router(searchRouter)
app.include_router(placeRouter)
app.include_router(websocketRouter)


@app.on_event("startup")
async def startup():
    await websocket_manager.start()


@app.on_event("shutdown")
async def shutdown():
    await websocket_manager.stop()
