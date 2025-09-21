# Rate Limiter Python (FastAPI)

Implementación clara y concisa de un **limitador de velocidad de peticiones** cumpliendo los requisitos:

- Identificar usuario por **token Bearer** (si existe) o **IP**.
- **Lectura**: máximo **10** solicitudes cada **30 s** (`GET /api/items`).
- **Login**: máximo **3** intentos cada **60 s** (`POST /auth/login`).
- Al superar el límite: **HTTP 429**, cuerpo con mensaje *"Has excedido el límite..."* y cabecera **Retry-After**.

## Estructura

```
app/
 ├─ main.py                  # Puntos finales y registro del middleware
 ├─ config.py                # Reglas de rate limit centralizadas
 ├─ middleware/
 │   └─ rate_limiter.py      # Middleware + SlidingWindowLimiter
 ├─ models/
 │   └─ schemas.py           # Esquemas Pydantic para request/response
 ├─ services/
 │   └─ auth.py              # Lógica simulada de autenticación
 └─ utils/
     └─ clock.py             # Reloj aislado para pruebas
requirements.txt
run.sh / run.bat
```

## Cómo ejecutar

1) Crear entorno e instalar dependencias:
```bash
python -m venv .venv
# Windows
.venv\Scripts\pip install -r requirements.txt
# Linux/macOS
source .venv/bin/activate && pip install -r requirements.txt
```

2) Iniciar servidor (modo desarrollo con recarga):
```bash
uvicorn app.main:app --reload
```
El servidor quedará en `http://127.0.0.1:8000`

## Probar
- **Lectura**: `GET http://127.0.0.1:8000/api/items` (límite 10/30s)
- **Login**: `POST http://127.0.0.1:8000/auth/login` con JSON:
```json
{ "username": "jose", "password": "123456" }
```
Si el login es exitoso, usar el token en:
```
Authorization: Bearer token-jose
```
De esta forma el limitador te identifica por **token** (y no por IP).

Cuando superes el límite, verás:
- **HTTP 429**
- Cabecera `Retry-After: <segundos>`
- Cuerpo: `{"detail":"Has excedido el límite para 'read'...'}`

## Buenas prácticas aplicadas
- Lógica centralizada en **middleware**.
- **Ventana deslizante en memoria** con `deque` (O(1) por petición).
- Funciones cortas y documentadas.
- Reglas configurables en `config.py`.
- Mensajes claros y cabeceras estándar.

## Extensiones rápidas
- Añadir reglas por ruta/método usando `classify_action`.
- Persistir contadores en Redis/DB para múltiples réplicas.
- Añadir cabeceras informativas: `X-RateLimit-Remaining`, etc.