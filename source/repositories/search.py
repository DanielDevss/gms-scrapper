from source.core.repository import Repository
from source.models.database.search import Search
from sqlalchemy import select

class SearchRepository(Repository):
    def findByOperation (self, operation: str):
        """Filtrar por operación (ref) de búsqueda"""
        return self._session.execute(
            select(Search).where(Search.ref == operation)
        ).scalar_one_or_none()
    
    def find(self, id: int):
        """Filtrar por id de búsqueda"""
        return self._session.get(Search, id)
    
    def save(self, search: Search) -> Search:
        """Guardar registro de busqueda"""
        self._session.add(search)
        self._session.commit()
        self._session.refresh(search)
        return search

    def start(self, ref: str, query: str, location: str) -> Search:
        """Inicia una nueva búsqueda (running=True)"""
        search = Search(ref=ref, query=query, location=location, running=True)
        return self.save(search)

    def finish(self, search: Search, error: str = None) -> Search:
        """Finaliza una búsqueda (running=False)"""
        search.running = False
        if error:
            search.error = error
        self._session.commit()
        self._session.refresh(search)
        return search
        