# main.py
import uvicorn
from fastapi import FastAPI
from services import router 

app = FastAPI(title="Social Media Profile Picture Generator")
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
