from fastapi import APIRouter
from source.api.controllers import placeController

router = APIRouter(prefix="/places", tags=["Places"])

router.get("/{operation}")(placeController.findByOperation)
