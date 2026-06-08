from pydantic import BaseModel


class User(BaseModel):
    id: int | None = None
    username: str
    full_name: str | None = None
    role: str | None = "user"
