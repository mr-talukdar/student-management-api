from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Student Management API is running", "version": "0.0.1"}
