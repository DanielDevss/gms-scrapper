from source.services.googleMapScraper import GoogleMapScraper
from source.services.ia.main import Assistant
from rich.markdown import Markdown
from rich.console import Console
from source.config.database import init_db
import os

def main ():
    try:
        init_db()
    except Exception as e:
        print(f"Error init_db: {e}")
    console = Console()

    searchPlace = ""
    searchLocation = ""

    while not searchPlace.strip():
        consoleClear()
        searchPlace = input("¿Qué lugares necesitas encontrar?: ")
    while not searchLocation.strip():
        consoleClear()
        searchLocation = input("¿Donde te interesa búscar?: ")

    gms = GoogleMapScraper()
    gms.search(search=searchPlace, location=searchLocation)
    gms.saveToJson()
    placesFound = gms.getPlaces()
    placesCount = len(placesFound)

    print (f"{searchPlace}\nSe encotrarón {placesCount} lugares")

    jsonData = gms.getJson()
    assistant = Assistant()

    prompt = ""
    while not prompt.strip():
        prompt = input("IA - ¿Qué necesitas saber acerca de estos lugares?: ")

    consoleClear()
    response = assistant.ask(prompt=prompt, context=jsonData)
    md = Markdown(response)
    console.print(md)


def consoleClear ():
    if os.name == "nt":
        os.system('cls')
    else:
        os.system("clear")

if __name__ == "__main__":
    main()