from source.core.eventListener import EventBus
from source.listeners.place import SaveInDB
from source.listeners.search import SearchInit, SearchFinish
from source.listeners.websocket import WebSocketSearchInit, WebSocketPlaceFound, WebSocketSearchFinish

bus = EventBus()

# Search
bus.subscribe('init_search', SearchInit())
bus.subscribe('finish_search', SearchFinish())

# Places
bus.subscribe('place_found', SaveInDB())

# WebSockets
bus.subscribe('init_search', WebSocketSearchInit())
bus.subscribe('place_found', WebSocketPlaceFound())
bus.subscribe('finish_search', WebSocketSearchFinish())