from fastapi import FastAPI

# Create FastAPI app
app = FastAPI()

# Root route (test if server is working)
@app.get("/")
def read_root():
    return {"message": "Backend is running 🚀"}

# Health check route
@app.get("/health")
def health_check():
    return {"status": "OK"}

# Sample test route
@app.get("/test")
def test_route():
    return {
        "message": "API is working",
        "success": True
    }