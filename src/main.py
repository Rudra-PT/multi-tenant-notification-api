from fastapi import FastAPI


app = FastAPI(title="Multi-Tenant Notification API")


@app.get("/")
async def root():
    return {"status": "System Online"}
