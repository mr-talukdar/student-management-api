import uuid

from pydantic import BaseModel, ConfigDict, Field


class jwt_payload(BaseModel):
    model_config = ConfigDict(extra="ignore")
    sub: str
    iat: float
    exp: float
    jti: uuid.UUID
    iss: str
    aud: str


class jwt_decoded(BaseModel):
    claims: jwt_payload


class Verify_Update_Password(BaseModel):
    verified: bool
    new_hash: str | None


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: str
    password: str


class OAuth2Response(BaseModel):
    access_token: str
    token_type: str = Field(default="bearer")
