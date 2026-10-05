from fastapi import FastAPI
from config import settings

app = FastAPI(title= settings.app_name)

@app.get("/health")
def root():
    return{"status": "ok"}
    

