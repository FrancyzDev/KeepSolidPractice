from dataclasses import dataclass
from typing import Optional, List


@dataclass
class User:
    id: Optional[int] = None
    username: str = ""
    password: str = ""
    favorites: List[int] = None

    def __post_init__(self):
        if self.favorites is None:
            self.favorites = []

    def to_public_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "favorites": self.favorites
        }

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "password": self.password,
            "favorites": self.favorites
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get('id'),
            username=data.get('username', ''),
            password=data.get('password', ''),
            favorites=data.get('favorites', [])
        )