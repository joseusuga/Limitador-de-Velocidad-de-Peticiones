from app.models.schemas import LoginRequest, TokenResponse

def authenticate(data: LoginRequest) -> TokenResponse:
    """
    Simula la autenticación.
    - Acepta cualquier usuario/clave no vacíos.
    - Devuelve un token simple (no JWT) para propósitos de la práctica.
    """
    if not data.username or not data.password:
        # En una app real lanzarías una excepción 401/400 según corresponda.
        # Aquí devolvemos un token vacío para simplificar la demo.
        raise ValueError("Credenciales inválidas")
    token = f"token-{data.username}"
    return TokenResponse(access_token=token)