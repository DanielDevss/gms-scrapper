from sqlalchemy import select
from source.core.repository import Repository
from source.models.database.place import Place
from source.models.database.search import Search
from source.models.gms.place import Place as GmsPlace

class PlaceRepository(Repository):
    def find(self, id: int) -> Place | None:
        return self._session.get(Place, id)

    def findByOperation(self, operation: str) -> list[Place]:
        return list(self._session.execute(
            select(Place).join(Search).where(Search.ref == operation)
        ).scalars().all())
    
    def save(self, payload: GmsPlace, search_id: int) -> Place:
        place = Place(
            ref=payload.operation,
            title=payload.title,
            map_url=payload.mapUrl,
            stars=payload.stars,
            reviews=payload.reviews,
            phone=payload.phone,
            image_url=payload.imageUrl,
            website=payload.website,
            address=payload.address,
            lat=payload.lat,
            lon=payload.lon,
            search_id=search_id,
        )
        self._session.add(place)
        self._session.commit()
        self._session.refresh(place)
        return place