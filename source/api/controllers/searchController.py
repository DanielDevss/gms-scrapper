from fastapi import BackgroundTasks
from source.api.dto.searchDto import SearchParams
from source.services.gms import scrapePlaces
from source.repositories.search import SearchRepository
import secrets

# region get operation

def find(operation: str):
    print(f"Operacion: {operation}")

    repo = SearchRepository()
    search = repo.findByOperation(operation)

    if search is None:
        return {"operation": operation, "status": "not_found"}
    return {
        "operation": operation,
        "status": "running" if search.running else "completed",
        "error": search.error,
        "query": search.query,
        "location": search.location,
        "created_at": search.created_at.isoformat() if search.created_at else None,
        "updated_at": search.updated_at.isoformat() if search.updated_at else None,
    }

# region busqueda

def searching(body: SearchParams, background_tasks: BackgroundTasks):
    query = f"{body.search} en {body.location}"
    print(f"Búsqueda: {query}")
    operation_id = secrets.token_hex(16)
    background_tasks.add_task(scrapePlaces, query, operation_id)
    return {"operation": operation_id}
