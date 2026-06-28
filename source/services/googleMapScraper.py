from source.services.gms import scrapePlaces
from source.models.gms.place import Place
from dataclasses import asdict
from typing import List
import json

class GoogleMapScraper:
    def __init__(self):
        self.__places: List[Place] = []
        self.__query: str = ""

    def search(self, search: str = "", location: str = ""):
        self.__query = f"{search} en {location}"
        self.__places = scrapePlaces(self.__query)
    
    def getPlaces(self) -> List[Place]:
        return self.__places
    
    def getFormatJson(self):
        return self.__formatToJson()
        
    def saveToJson(self):
        with open("places.json", "w", encoding="utf-8") as f:
            json.dump(self.__formatToJson(), f, ensure_ascii=False, indent=2)
        print(f"Guardado {len(self.__places)} lugares en place.json")

    def getJson(self) -> str:
        return json.dumps(self.__formatToJson(), ensure_ascii=False, indent=2)

    
    def __formatToJson(self):
        data = []
        
        for place in self.__places:
            reviewList = []

            for review in place.comments:
                reviewList.append({
                    "_id": review.id,
                    "name": review.name,
                    "content": review.content,
                    "stars": review.stars
                })

            data.append({
                "_id": place.id,
                "title": place.title,
                "phone": place.phone,
                "address": place.address,
                "imageUrl": place.imageUrl,
                "latitude": place.lat,
                "longitude":  place.lon,
                "website": place.website,
                "stars": place.stars,
                "reviews": place.reviews,
                "reviewsList": reviewList
            })

        return data
        

