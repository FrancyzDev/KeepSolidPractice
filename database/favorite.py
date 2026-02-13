from dataclasses import dataclass
from typing import Optional


@dataclass
class Favorite:
    id: Optional[int] = None
    user_id: int = 0
    book_id: int = 0

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "book_id": self.book_id
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get('id'),
            user_id=data.get('user_id', 0),
            book_id=data.get('book_id', 0)
        )