from source.core.eventListener import Listener
from source.repositories.search import SearchRepository

class SearchInit (Listener):

    def handle(self, payload):
        ref = payload['operation']
        query = payload['query'].split(" en ")[0]
        location = payload['query'].split(" en ")[1]

        print(f"[{ref}] - Se ha iniciado una búsqueda: {query}")
        repo = SearchRepository()
        repo.start(ref=ref, query=query, location=location)
        print(f"[{ref}] - Registrada en DB")


class SearchFinish (Listener):

    def handle(self, payload):
        operation = payload["operation"]
        error = payload.get("error")

        if error:
            print(f"[{operation}] - Error en la búsqueda: {error}")
        else:
            print(f"[{operation}] - Finalizando búsqueda")

        repo = SearchRepository()
        search = repo.findByOperation(operation)
        if search is None:
            print(f"[{operation}] - No se encontró la búsqueda")
            return

        repo.finish(search, error=error)

        if error:
            print(f"[{operation}] - Error registrado en DB")
        else:
            print(f"[{operation}] - Búsqueda finalizada correctamente")