from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from source.core.websocketManager import websocket_manager

router = APIRouter()


@router.websocket("/ws/{operation}")
async def websocket_endpoint(websocket: WebSocket, operation: str):
    await websocket_manager.connect(operation, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(operation, websocket)
