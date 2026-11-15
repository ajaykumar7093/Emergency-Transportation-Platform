import json
from typing import Dict, List, Any
from fastapi import WebSocket
from app.core.logging import logger


class ConnectionManager:
    def __init__(self):
        # Room -> list of WebSocket connections
        self.rooms: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, room: str):
        await websocket.accept()
        if room not in self.rooms:
            self.rooms[room] = []
        self.rooms[room].append(websocket)
        logger.info(f"WebSocket client connected to room: {room} (Total in room: {len(self.rooms[room])})")

    def disconnect(self, websocket: WebSocket, room: str):
        if room in self.rooms and websocket in self.rooms[room]:
            self.rooms[room].remove(websocket)
            if not self.rooms[room]:
                del self.rooms[room]
            logger.info(f"WebSocket client disconnected from room: {room}")

    async def broadcast_to_room(self, room: str, message: Dict[str, Any]):
        if room in self.rooms:
            payload = json.dumps(message, default=str)
            dead_sockets = []
            for connection in self.rooms[room]:
                try:
                    await connection.send_text(payload)
                except Exception as e:
                    logger.debug(f"Failed to send to WebSocket in room {room}: {e}")
                    dead_sockets.append(connection)
            for dead in dead_sockets:
                self.disconnect(dead, room)

    async def broadcast_tracking(self, emergency_id: int, tracking_data: Dict[str, Any]):
        await self.broadcast_to_room(f"tracking_{emergency_id}", {
            "type": "LOCATION_UPDATE",
            "data": tracking_data
        })

    async def broadcast_dispatch(self, event_type: str, data: Dict[str, Any]):
        await self.broadcast_to_room("dispatch", {
            "type": event_type,
            "data": data
        })


ws_manager = ConnectionManager()
