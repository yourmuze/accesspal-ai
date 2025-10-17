from fastapi import FastAPI
from api.routes import auth
from api.routes import auth, scan, ai

app = FastAPI(title="AccessPal AI")

app.include_router(auth.router)
app.include_router(ai.router)
app.include_router(scan.router)

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "AccessPal AI backend is running!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
