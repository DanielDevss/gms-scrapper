from source.repositories.place import PlaceRepository

def findByOperation (operation: str):
    operation_id = operation
    repo = PlaceRepository()
    places = repo.findByOperation(operation_id)
    
    return places