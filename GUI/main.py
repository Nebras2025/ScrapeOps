from fastapi import FastAPI, GET

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Welcome to the FastAPI application!"}