import asyncio
import json
from fastapi import WebSocket
from typing import Dict, List


class WebSocketManager:
    def __init__(self):
        self._connections: Dict[str, List[WebSocket]] = {}
        self._queue: asyncio.Queue = None
        self._task: asyncio.Task = None

    async def start(self):
        self._queue = asyncio.Queue()
        self._task = asyncio.create_task(self._worker())

    async def stop(self):
        if self._task:
            self._task.cancel()
            self._task = None

    async def _worker(self):
        while True:
            try:
                operation, data = await self._queue.get()
                await self._send_to_operation(operation, data)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"[WebSocket] Error en worker: {e}")

    async def connect(self, operation: str, websocket: WebSocket):
        await websocket.accept()
        if operation not in self._connections:
            self._connections[operation] = []
        self._connections[operation].append(websocket)

    def disconnect(self, operation: str, websocket: WebSocket):
        if operation not in self._connections:
            return
        self._connections[operation].remove(websocket)
        if not self._connections[operation]:
            del self._connections[operation]

    def send_to_operation(self, operation: str, data: dict):
        if self._queue is None:
            return
        self._queue.put_nowait((operation, data))

    async def _send_to_operation(self, operation: str, data: dict):
        if operation not in self._connections:
            return
        message = json.dumps(data, ensure_ascii=False)
        stale = []
        for ws in self._connections[operation]:
            try:
                await ws.send_text(message)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self._connections[operation].remove(ws)
        if operation in self._connections and not self._connections[operation]:
            del self._connections[operation]


websocket_manager = WebSocketManager()
