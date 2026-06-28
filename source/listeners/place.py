from source.core.eventListener import Listener
from source.models.gms.place import Place as GmsPlace
from source.repositories.search import SearchRepository
from source.repositories.place import PlaceRepository

class SaveInDB(Listener):

    def handle(self, payload: GmsPlace):
        print(f"Se encontro {payload.title}")

        searchRepository = SearchRepository()
        search = searchRepository.findByOperation(payload.operation)
        if search is None:
            print(f"  -> No se encontró la operación {payload.operation}")
            return

        placeRepository = PlaceRepository()
        placeRepository.save(payload, search.id)
        print(f"  -> Guardado en DB correctamente")
        

