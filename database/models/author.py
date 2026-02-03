from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Author:
    id: Optional[int] = None
    name: str = ""
    birth_date: Optional[datetime] = None

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "birth_date": self.birth_date.strftime('%Y-%m-%d') if self.birth_date else None
        }

    @classmethod
    def from_dict(cls, data):
        birth_date = data.get('birth_date')
        if isinstance(birth_date, str):
            birth_date = datetime.strptime(birth_date, '%Y-%m-%d')

        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            birth_date=birth_date
        )