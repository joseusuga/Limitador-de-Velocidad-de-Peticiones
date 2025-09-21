from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from app.middleware.rate_limiter import RateLimiterMiddleware
from app.models.schemas import LoginRequest
from app.services.auth import authenticate

app = FastAPI(title="Rate Limiter Demo (FastAPI)")

# Registrar middleware de limitación
app.add_middleware(RateLimiterMiddleware)

@app.get("/api/items")
def list_items():
    """
    Endpoint de lectura (regla: 10 solicitudes cada 30s).
    Devuelve una lista de ejemplos.
    """
    return [{"id": 1, "name": "teclado"}, {"id": 2, "name": "mouse"}]

@app.post("/auth/login")
def login(body: LoginRequest):
    """
    Endpoint de login (regla: 3 por minuto).
    Al autenticar, devuelve un token que puede usarse en Authorization: Bearer <token>
    para que el limitador identifique al usuario por token en vez de IP.
    """
    try:
        token = authenticate(body)
        return token
    except ValueError as e:
        # Un error de credenciales típicamente sería 401
        raise HTTPException(status_code=401, detail=str(e))

@app.get("/")
def root():
    return {"ok": True, "message": "Servidor en línea. Usa /api/items y /auth/login."}

# Manejador global opcional para 429 (por si otras partes lo lanzaran)
@app.exception_handler(429)
def too_many_requests_handler(_, exc):
    # Este handler se incluye por completitud; el middleware ya devuelve 429 con JSON.
    return JSONResponse({"detail": "Demasiadas solicitudes"}, status_code=429)