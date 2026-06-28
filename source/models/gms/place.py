# source/models/gms.py
import hashlib
from typing import List
import re

class Review:
    
    def __init__ (self, name=None, content=None, stars=0.0, id=None):
        self.id = id
        self.name = name
        self.content = content
        self.stars = stars

class Place:

    address: str = None
    phone: str = None
    imageUrl: str = None
    lat: str = None
    lon: str = None
    website: str = None
    comments = List[Review]

    def __init__(self,operation=None, title="", mapUrl="", stars=0.0, reviews=0, phone=None):
        self.operation = operation
        self.title = title
        self.mapUrl = mapUrl
        self.stars = float(stars) if stars else 0.0
        self.reviews = int(reviews) if reviews else 0
        self.phone = phone
        self.generateId()
        self.extractCoordinates()

    def generateId(self):
        if self.title:
            titleNormalize = ' '.join(self.title.lower().strip().split())
            self.id = hashlib.md5(titleNormalize.encode("utf-8")).hexdigest()
        else:
            self.id = hashlib.md5(str(hash(self)).encode()).hexdigest()

    def extractCoordinates(self):
        lat_match = re.search(r'!3d([-\d.]+)', self.mapUrl)
        lon_match = re.search(r'!4d([-\d.]+)', self.mapUrl)

        if lat_match and lon_match:
            lat = float(lat_match.group(1))
            lon = float(lon_match.group(1))

            self.lat = lat
            self.lon = lon
        