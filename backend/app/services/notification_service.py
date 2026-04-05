import asyncio
from collections import defaultdict

from fastapi import WebSocket


class NotificationBroker:
    def __init__(self) -> None:
        self.ws_connections: dict[str, list[WebSocket]] = defaultdict(list)
        self.sse_queues: dict[str, list[asyncio.Queue]] = defaultdict(list)

    async def connect_websocket(self, channel: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.ws_connections[channel].append(websocket)

    def disconnect_websocket(self, channel: str, websocket: WebSocket) -> None:
        if websocket in self.ws_connections[channel]:
            self.ws_connections[channel].remove(websocket)

    async def subscribe_sse(self, channel: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self.sse_queues[channel].append(queue)
        return queue

    def unsubscribe_sse(self, channel: str, queue: asyncio.Queue) -> None:
        if queue in self.sse_queues[channel]:
            self.sse_queues[channel].remove(queue)

    async def publish(self, channel: str, payload: dict) -> None:
        for websocket in list(self.ws_connections[channel]):
            await websocket.send_json(payload)
        for queue in self.sse_queues[channel]:
            await queue.put(payload)


notification_broker = NotificationBroker()
