from __future__ import annotations
from typing import Deque, Dict, Tuple
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from collections import deque
import threading
from app.utils.clock import now
from app.config import READ_RULE, LOGIN_RULE, RateLimitRule

class SlidingWindowLimiter:
    """
    Sliding-window rate limiter (en memoria) por clave (usuario/acción).
    Guarda timestamps (segundos) de las solicitudes admitidas.
    Thread-safe con un lock global simple (suficiente para uvicorn en local).
    """
    def __init__(self):
        self._buckets: Dict[str, Deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str, rule: RateLimitRule) -> Tuple[bool, float]:
        """
        Devuelve (allow, retry_after_seconds).
        - Si allow==True -> retry_after_seconds=0
        - Si allow==False -> segundos a esperar para el siguiente intento
        """
        t = now()
        with self._lock:
            dq = self._buckets.setdefault(key, deque())
            # Evict timestamps fuera de ventana
            window_start = t - rule.window_seconds
            while dq and dq[0] <= window_start:
                dq.popleft()

            if len(dq) < rule.max_requests:
                dq.append(t)
                return True, 0.0

            # Al límite: calcular espera hasta que el más viejo salga de la ventana
            oldest = dq[0]
            retry_after = max(0.0, rule.window_seconds - (t - oldest))
            return False, retry_after

def identify_user(req: Request) -> str:
    """
    Identifica al usuario por token Bearer si existe; si no, por IP.
    """
    auth = req.headers.get("authorization") or req.headers.get("Authorization")
    if auth and auth.lower().startswith("bearer "):
        token = auth.split(" ", 1)[1].strip()
        if token:
            return f"token:{token}"
    client = req.client.host if req.client else "unknown"
    return f"ip:{client}"

def classify_action(req: Request) -> str:
    """
    Clasifica la acción para aplicar la regla correcta.
    - Lectura de datos: GET sobre /api/items -> 'read'
    - Inicio de sesión: POST sobre /auth/login -> 'login'
    Si no coincide, se usa 'default' y no se limita (puedes extenderlo).
    """
    path = req.url.path.rstrip("/")
    method = req.method.upper()
    if method == "GET" and path == "/api/items":
        return "read"
    if method == "POST" and path == "/auth/login":
        return "login"
    return "default"

def rule_for(action: str) -> RateLimitRule | None:
    if action == "read":
        return READ_RULE
    if action == "login":
        return LOGIN_RULE
    return None

class RateLimiterMiddleware(BaseHTTPMiddleware):
    """
    Middleware centralizado que aplica límites según la acción detectada.
    - Responde 429 con 'Retry-After' y mensaje claro cuando se supera el límite.
    """
    def __init__(self, app):
        super().__init__(app)
        self._limiter = SlidingWindowLimiter()

    async def dispatch(self, request: Request, call_next):
        action = classify_action(request)
        rule = rule_for(action)

        if rule is None:
            # No hay regla: dejar pasar
            return await call_next(request)

        user_id = identify_user(request)
        key = f"{user_id}|{action}"
        allowed, wait = self._limiter.check(key, rule)

        if allowed:
            response: Response = await call_next(request)
            # Añadir cabecera informativa opcional
            response.headers.setdefault("X-RateLimit-Policy", f"{action}:{rule.max_requests}/{rule.window_seconds}s")
            return response

        # Al superar el límite
        retry_after = int(wait) if wait > 0 else 1
        payload = {
            "detail": f"Has excedido el límite para '{action}'. Intenta de nuevo en {retry_after} segundos."
        }
        return JSONResponse(payload, status_code=429, headers={"Retry-After": str(retry_after)})