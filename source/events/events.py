from source.core.eventListener import EventBus
from source.listeners.place import SaveInDB
from source.listeners.search import SearchInit, SearchFinish

bus = EventBus()

# Search
bus.subscribe('init_search', SearchInit())
bus.subscribe('finish_search', SearchFinish())

# Places
bus.subscribe('place_found', SaveInDB())