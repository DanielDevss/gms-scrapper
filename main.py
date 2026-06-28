from fastapi import FastAPI
from source.api.routes.searchRoute import router as searchRouter
from source.api.routes.placeRoute import router as placeRouter
from source.config.database import init_db

app = FastAPI()
init_db()

app.include_router(searchRouter)
app.include_router(placeRouter)
