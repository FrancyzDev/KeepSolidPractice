from dataclasses import dataclass
from typing import Optional, List


@dataclass
class User:
    id: Optional[int] = None
    username: str = ""
    email: str = ""
    password: str = ""
    role: str = ""
    token: str = ""

    def to_public_dict(self):
        return {
            "id": self.id,
            "username": self.username
        }

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "password": self.password,
            "role": self.role,
            "token": self.token,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get('id'),
            username=data.get("username"),
            password=data.get('password'),
            email=data.get('email'),
            role=data.get('role'),
            token=data.get('token')
        )