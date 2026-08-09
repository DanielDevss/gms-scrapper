# Skill: Google Maps Scraper API

> Documentación tipo skill para que una IA pueda usar esta API de manera autónoma.

---

## 📦 Descripción del Proyecto

API en **Python 3.13+** con **FastAPI** que scrappeo resultados de Google Maps. Recibe un término de búsqueda y una ubicación, lanza un navegador Chromium via **Playwright** con **playwright-stealth**, extrae lugares con sus reseñas, coordenadas y detalles, y los persiste en una base de datos **SQLite** vía **SQLAlchemy**.

---

## 🚀 Inicio Rápido

### Requisitos

- Python >=3.13
- `uv` (package manager)
- Playwright Chromium instalado: `playwright install chromium`
- Archivo `.env` con: `OLLAMA_APIKEY=<tu_bearer_token>`

### Instalación

```bash
uv sync
playwright install chromium
```

### Ejecutar Servidor

```bash
fastapi dev main.py
# o
uvicorn main:app --reload
```

El servidor se levanta en `http://localhost:8000`.

---

## 🧠 Arquitectura Interna (para que la IA entienda el flujo)

### Flujo de una búsqueda

1. **POST /search** → recibe `{search, location}`
2. Se genera un `operation_id` (token hex de 16 bytes)
3. Se lanza `scrapePlaces(query, operation_id)` como **background task**
4. El scraper publica eventos en un `EventBus`:
   - `'init_search'` → crea registro en tabla `searches` (status: running)
   - `'place_found'` (por cada lugar) → guarda en tabla `places`
   - `'finish_search'` → marca `searches.running = False`
5. Si ocurre un error durante el scraping, se captura con try/except y se publica `'finish_search'` con el campo `error` incluido.
6. Cada evento (`'init_search'`, `'place_found'`, `'finish_search'`) también se envía en tiempo real por **WebSocket** a los clientes conectados a `ws://localhost:8000/ws/{operation_id}`.
7. **GET /search/{operation}** → consulta estado (incluye `error` si ocurrió uno)
8. **GET /places/{operation}** → obtiene lugares guardados

### Estructura de Archivos Relevante

```
main.py                              # FastAPI app, monta routers
source/
├── api/
│   ├── routes/
│   │   ├── searchRoute.py           # Router /search
│   │   ├── placeRoute.py            # Router /places
│   │   └── websocketRoute.py        # Router /ws (WebSocket)
│   ├── controllers/
│   │   ├── searchController.py      # Lógica de endpoints
│   │   └── placeController.py
│   └── dto/
│       └── searchDto.py             # Pydantic: SearchParams
├── services/
│   ├── gms.py                       # Core: scrapePlaces() y helpers
│   ├── googleMapScraper.py          # Clase GoogleMapScraper (wrapper)
│   └── ia/
│       └── main.py                  # Assistant (Ollama)
├── models/
│   ├── gms/place.py                 # Place + Review (dominio/scraped)
│   └── database/
│       ├── place.py                 # ORM Place (tabla: places)
│       └── search.py                # ORM Search (tabla: searches)
├── repositories/
│   ├── place.py                     # PlaceRepository
│   └── search.py                    # SearchRepository
├── listeners/
│   ├── search.py                    # SearchInit + SearchFinish
│   ├── place.py                     # SaveInDB
│   └── websocket.py                 # WebSocketSearchInit + WebSocketPlaceFound + WebSocketSearchFinish
├── events/
│   └── events.py                    # EventBus global + suscripciones
├── core/
│   ├── eventListener.py             # EventBus + Listener abstracto
│   ├── repository.py                # Repository base
│   └── websocketManager.py          # WebSocketManager (cola + envío thread-safe)
└── config/
    └── database.py                  # SQLAlchemy engine + init_db()
```

---

## 🌐 Endpoints de la API

### 1. Iniciar una Búsqueda

**`POST /search`**

Inicia el scraping en segundo plano. Devuelve un `operation_id` para跟踪 el progreso.

#### Request Body

```json
{
  "search": "sushi",
  "location": "Zapopan"
}
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `search` | `string` | Término a buscar (ej: "sushi", "tacos") |
| `location` | `string` | Ubicación (ej: "Zapopan", "CDMX") |

#### Response `200 OK`

```json
{
  "operation": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
}
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `operation` | `string` | Token único de 32 caracteres hex para identificar esta búsqueda |

#### Notas para la IA

- La query internamente se construye como `"{search} en {location}"`.
- El scraper abre un navegador **visible** (headless=False).
- Usa selectores en español ("estrellas", "Ver mas").
- El scraping puede tardar de 10 segundos a varios minutos según el número de resultados.
- Los resultados se persisten automáticamente en SQLite (`app.db`).

---

### 2. Consultar Estado de una Búsqueda

**`GET /search/{operation}`**

Verifica si una búsqueda sigue en progreso o ya terminó.

#### Parámetros de Ruta

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `operation` | `string` | El `operation_id` devuelto por POST /search |

#### Response `200 OK`

```json
{
  "operation": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "status": "completed",
  "error": null,
  "query": "sushi en Zapopan",
  "location": "Zapopan",
  "created_at": "2026-06-28T12:00:00",
  "updated_at": "2026-06-28T12:02:30"
}
```

En caso de error:

```json
{
  "operation": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "status": "completed",
  "error": "Message: no such element: Unable to locate element: input[name='q']\n  (Session info: chrome-124.0.6367.91)",
  "query": "sushi en Zapopan",
  "location": "Zapopan",
  "created_at": "2026-06-28T12:00:00",
  "updated_at": "2026-06-28T12:00:15"
}
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `status` | `string` | `"running"` | `"completed"` | `"not_found"` |
| `error` | `string` o `null` | Mensaje de error si el scraping falló |
| `query` | `string` | Query completa usada para scrapear |
| `location` | `string` | Ubicación solicitada |
| `created_at` | `string (ISO 8601)` o `null` | Fecha de inicio |
| `updated_at` | `string (ISO 8601)` o `null` | Fecha de última actualización |

#### Notas para la IA

- Si `status` es `"running"`, esperar unos segundos y reintentar.
- Si `status` es `"not_found"`, el `operation_id` no existe.
- Una vez `"completed"` y `error` es `null`, los lugares están listos para consultarse.
- Si `"completed"` pero `error` tiene un valor, el scraping falló y no hay datos disponibles.

---

### 3. Obtener Lugares Scrapeados

**`GET /places/{operation}`**

Devuelve todos los lugares guardados para una operación de búsqueda.

#### Parámetros de Ruta

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `operation` | `string` | El `operation_id` devuelto por POST /search |

#### Response `200 OK`

```json
[
  {
    "id": 1,
    "ref": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
    "title": "Sushi Shop",
    "map_url": "https://www.google.com/maps/place/...!3d20.716...!4d-103.392...",
    "stars": 4.5,
    "reviews": 230,
    "phone": "3312345678",
    "image_url": "https://...",
    "website": "https://sushishop.com",
    "address": "Av. Patria 123, Zapopan",
    "lat": 20.716,
    "lon": -103.392,
    "created_at": "2026-06-28T12:01:00",
    "updated_at": "2026-06-28T12:01:00",
    "search_id": 1
  }
]
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | `int` | ID interno en DB |
| `ref` | `string` | Mismo `operation_id` de la búsqueda |
| `title` | `string` | Nombre del lugar |
| `map_url` | `string` | URL completa de Google Maps (contiene coordenadas `!3d...!4d...`) |
| `stars` | `float` | Calificación promedio (0.0 a 5.0) |
| `reviews` | `int` | Número de reseñas |
| `phone` | `string` o `null` | Teléfono |
| `image_url` | `string` o `null` | URL de imagen del lugar |
| `website` | `string` o `null` | Sitio web |
| `address` | `string` o `null` | Dirección |
| `lat` | `float` o `null` | Latitud (extraída de `map_url`) |
| `lon` | `float` o `null` | Longitud (extraída de `map_url`) |
| `search_id` | `int` | FK a la tabla `searches` |

#### Notas para la IA

- Devuelve **solo los lugares**, no las reseñas individuales (el modelo GMS `Place` tiene reseñas en `comments`, pero el ORM `Place` no las persiste).
- Si la operación no existe o no tiene lugares, devuelve `[]`.
- Las coordenadas `lat`/`lon` se extraen mediante regex de `map_url` (patrones `!3d{lat}` y `!4d{lon}`).
- Para obtener datos con reseñas incluidas, usar la clase `GoogleMapScraper` directamente (ver sección Uso Programático).

---

### 4. WebSocket — Eventos en Tiempo Real

**`ws://localhost:8000/ws/{operation}`**

Conecta a un canal WebSocket para recibir eventos en tiempo real del scraping de una operación específica.

#### Parámetros de Ruta

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `operation` | `string` | El `operation_id` devuelto por POST /search |

#### Eventos que recibe el cliente

Cada vez que ocurre un evento durante el scraping, el servidor envía un mensaje JSON:

**init_search — Búsqueda iniciada**
```json
{
  "op": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "running": true,
  "message": "Búsqueda iniciada: sushi en Zapopan"
}
```

**place_found — Se encontró un lugar**
```json
{
  "op": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "running": true,
  "message": "Se encontró: Sushi Shop",
  "place": {
    "title": "Sushi Shop",
    "stars": 4.5,
    "reviews": 230,
    "address": "Av. Patria 123, Zapopan",
    "phone": "3312345678",
    "website": "https://sushishop.com",
    "lat": 20.716,
    "lon": -103.392
  }
}
```

**finish_search — Búsqueda finalizada**
```json
{
  "op": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "running": false,
  "message": "Búsqueda finalizada"
}
```

**finish_search — Error durante el scraping**
```json
{
  "op": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
  "running": false,
  "message": "Error: Message: no such element..."
}
```

#### Notas para la IA

- El cliente **solo recibe mensajes**; no necesita enviar nada (aunque debe mantener el WebSocket abierto enviando pings o simplemente sin cerrarlo).
- Conectar el WebSocket **antes** o **después** de iniciar la búsqueda no importa: los eventos se envían solo a quienes estén conectados en ese momento.
- Si el cliente se desconecta y reconecta, no se reenvían eventos pasados.

#### Ejemplo cliente JavaScript

```javascript
const ws = new WebSocket("ws://localhost:8000/ws/a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6");
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data.op, data.message);
};
ws.onclose = () => console.log("WebSocket cerrado");
```

#### Ejemplo cliente Python

```python
import asyncio
import json

async def listen(operation_id):
    async with websockets.connect(f"ws://localhost:8000/ws/{operation_id}") as ws:
        async for message in ws:
            data = json.loads(message)
            print(f"[{data['op']}] {data['message']}")

asyncio.run(listen("a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"))
```

---

## 📊 Modelos de Datos

### SearchParams (Request Body)

```python
class SearchParams(BaseModel):
    search: str
    location: str
```

### Place (GMS - Datos Scrapeados con Reseñas)

```python
class Review:
    id: str          # data-review-id del elemento HTML
    name: str        # Nombre del revisor
    content: str     # Texto de la reseña
    stars: float     # Calificación (0.0-5.0)

class Place:
    operation: str   # operation_id
    id: str          # MD5 del título normalizado
    title: str       # Nombre del lugar
    mapUrl: str      # URL de Google Maps
    stars: float     # Calificación promedio
    reviews: int     # Cantidad de reseñas
    phone: str       # Teléfono
    imageUrl: str    # URL de imagen
    address: str     # Dirección
    website: str     # Sitio web
    lat: float       # Latitud
    lon: float       # Longitud
    comments: list[Review]  # Lista de reseñas
```

### Place (ORM - Tabla `places` en SQLite)

| Columna | Tipo | Notas |
|---------|------|-------|
| id | Integer | PK, autoincrement |
| ref | String(64) | operation_id, index |
| title | String(125) | |
| map_url | Text | |
| stars | Float | |
| reviews | Integer | |
| phone | String(15) | nullable |
| image_url | String(250) | nullable |
| website | String(250) | nullable |
| address | String(100) | nullable |
| lat | Float | nullable |
| lon | Float | nullable |
| created_at | DateTime | |
| updated_at | DateTime | |
| search_id | Integer | FK → searches.id |

### Search (ORM - Tabla `searches` en SQLite)

| Columna | Tipo | Notas |
|---------|------|-------|
| id | Integer | PK, autoincrement |
| ref | String(64) | Unique, operation_id |
| query | String(100) | Query completa |
| location | String(100) | Ubicación |
| running | Boolean | True mientras scrapea |
| error | String(500) | nullable, mensaje de error si falló |
| created_at | DateTime | |
| updated_at | DateTime | |

Relación: `Search` 1 → N `Place`

Si el scraping falla, `running` se marca como `False` y el mensaje de error se guarda en `error`.

---

## 🔧 Uso Programático (Python)

Para IAs que quieran integrar el scraper directamente (sin HTTP):

```python
from source.services.gms import scrapePlaces

# Scrapear (abre navegador, bloquea hasta terminar)
places = scrapePlaces("sushi en Zapopan")

# Cada place es un objeto Place del modelo GMS (con reseñas en .comments)
for place in places:
    print(place.title, place.stars, len(place.comments))
```

O usando la clase wrapper:

```python
from source.services.googleMapScraper import GoogleMapScraper

scraper = GoogleMapScraper()
scraper.search("sushi", "Zapopan")

# Acceder a datos
places = scraper.getPlaces()
json_data = scraper.getJson()

# Guardar a archivo
scraper.saveToJson()  # -> places.json
```

---

## 📝 Flujo Recomendado para la IA

```
1. USER proporciona search + location
2. IA hace POST /search → recibe operation_id
3. IA abre WebSocket en ws://localhost:8000/ws/{operation} para recibir eventos en vivo
4. IA hace GET /search/{operation} en loop hasta status="completed"
   (esperar ~2-3s entre intentos)
5. Si error no es null → el scraping falló, informar al usuario y terminar
6. IA hace GET /places/{operation} → obtiene los lugares
7. IA procesa/analiza los datos según necesidad del usuario
```

---

## ⚙️ Configuración

| Variable | Valor | Dónde |
|----------|-------|-------|
| Python | >=3.13 | `.python-version`, `pyproject.toml` |
| DB | SQLite → `app.db` | `source/config/database.py` |
| Ollama Host | `https://ollama.com` | `source/services/ia/main.py` |
| Ollama Model | `gemma3:12b-cloud` | `source/services/ia/main.py` |
| Ollama API Key | `OLLAMA_APIKEY` en `.env` | `.env` |
| Navegador | Chromium, headless=False | `source/services/gms.py` |
| Stealth | playwright-stealth activado | `source/services/gms.py` |
| Locale | Español | Selectores en `source/services/gms.py` |

---

## ⚠️ Limitaciones Conocidas

1. El scraper **no es headless** (abre el navegador visible para evitar detección).
2. Los selectores están en **español** ("estrellas", "Revisiones", "Ver mas").
3. Las reseñas se guardan en el objeto `Place` del modelo GMS, **no** se persisten en la DB. Solo los metadatos del lugar se guardan en SQLite.
4. Depende de la estructura HTML de Google Maps (puede romperse si Google actualiza).
5. El scraper usa delays aleatorios (1-3s) entre acciones para simular comportamiento humano.
6. La API de Ollama requiere un bearer token válido en `.env`.
