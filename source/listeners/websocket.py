from source.core.eventListener import Listener
from source.core.websocketManager import websocket_manager
from source.models.gms.place import Place as GmsPlace


class WebSocketSearchInit(Listener):
    def handle(self, payload):
        operation = payload["operation"]
        query = payload["query"]
        websocket_manager.send_to_operation(operation, {
            "op": operation,
            "running": True,
            "message": f"Búsqueda iniciada: {query}"
        })


class WebSocketPlaceFound(Listener):
    def handle(self, payload: GmsPlace):
        websocket_manager.send_to_operation(payload.operation, {
            "op": payload.operation,
            "running": True,
            "message": f"Se encontró: {payload.title}",
            "place": {
                "title": payload.title,
                "stars": payload.stars,
                "reviews": payload.reviews,
                "address": payload.address,
                "phone": payload.phone,
                "website": payload.website,
                "lat": payload.lat,
                "lon": payload.lon,
            }
        })


class WebSocketSearchFinish(Listener):
    def handle(self, payload):
        operation = payload["operation"]
        error = payload.get("error")
        if error:
            message = f"Error: {error}"
        else:
            message = "Búsqueda finalizada"
        websocket_manager.send_to_operation(operation, {
            "op": operation,
            "running": False,
            "message": message
        })
