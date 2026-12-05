from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: EmailStr


class DocumentResponse(BaseModel):
    id: int
    filename: str
    page_count: int
    status: str
    created_at: str


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=10)


class SourceResponse(BaseModel):
    document_id: int
    filename: str
    page_number: int
    excerpt: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]
