from fastapi import APIRouter
from source.api.controllers import searchController

router = APIRouter(prefix="/search", tags=["Search"])

router.get("/{operation}")(searchController.find)
router.post("")(searchController.searching)
