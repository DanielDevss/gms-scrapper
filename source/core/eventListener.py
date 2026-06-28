from abc import ABC, abstractmethod
from collections import defaultdict

class Listener (ABC):
    @abstractmethod
    def handle(self, payload):
        pass

class EventBus:
    def __init__ (self):
        self.__listeners: dict[str, list[Listener]] = defaultdict(list)

    def subscribe(self, event_name: str, listener: Listener):
        if listener not in self.__listeners[event_name]:
            self.__listeners[event_name].append(listener)

    def publish(self, event_name: str, payload=None):
        for listener in self.__listeners[event_name]:
            try:
                listener.handle(payload)
            except Exception as e:
                print(f"Listener error en '{event_name}' ({listener}): {e}")
