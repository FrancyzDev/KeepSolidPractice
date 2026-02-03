from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class Book:
    id: Optional[int] = None
    title: str = ""
    genre_ids: List[int] = None
    author_ids: List[int] = None
    publication_date: Optional[datetime] = None

    def __post_init__(self):
        if self.genre_ids is None:
            self.genre_ids = []
        if self.author_ids is None:
            self.author_ids = []

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "genres": self.genre_ids,
            "authors": self.author_ids,
            "publication_date": self.publication_date.strftime('%Y-%m-%d') if self.publication_date else None
        }

    @classmethod
    def from_dict(cls, data):
        publication_date = data.get('publication_date')
        if isinstance(publication_date, str):
            publication_date = datetime.strptime(publication_date, '%Y-%m-%d')

        return cls(
            id=data.get('id'),
            title=data.get('title', ''),
            genre_ids=data.get('genres', []),
            author_ids=data.get('authors', []),
            publication_date=publication_date
        )