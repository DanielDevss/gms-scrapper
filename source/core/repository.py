from source.config.database import get_session
from abc import ABC

class Repository (ABC):
    def __init__(self):
        self._session = get_session()

    def close(self):
        self._session.close()

    def __del__(self):
        self.close()
