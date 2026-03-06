from fastapi import FastAPI

app = FastAPI(title="Payment Gateway")


@app.get("/")
async def root():
    return {"message": "Hello World"}
