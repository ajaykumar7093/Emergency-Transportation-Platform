from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.websocket.connection_manager import ws_manager
from app.core.security import decode_access_token
from app.core.logging import logger

ws_router = APIRouter()


@ws_router.websocket("/ws/tracking/{emergency_id}")
async def websocket_tracking_endpoint(
    websocket: WebSocket,
    emergency_id: int,
    token: str = Query(None)
):
    room_name = f"tracking_{emergency_id}"
    await ws_manager.connect(websocket, room_name)
    try:
        while True:
            # Keep socket alive and receive client pings/messages
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, room_name)
    except Exception as e:
        logger.debug(f"WebSocket error on tracking room {room_name}: {e}")
        ws_manager.disconnect(websocket, room_name)


@ws_router.websocket("/ws/dispatch")
async def websocket_dispatch_endpoint(
    websocket: WebSocket,
    token: str = Query(None)
):
    room_name = "dispatch"
    await ws_manager.connect(websocket, room_name)
    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, room_name)
    except Exception as e:
        logger.debug(f"WebSocket error on dispatch room: {e}")
        ws_manager.disconnect(websocket, room_name)
