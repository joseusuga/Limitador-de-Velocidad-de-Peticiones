from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    username: str = Field(..., examples=["jose"]
    )
    password: str = Field(..., examples=["123456"]
    )

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"