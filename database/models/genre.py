from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Genre:
    id: Optional[int] = None
    name: str = ""

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get('id'),
            name=data.get('name', '')
        )