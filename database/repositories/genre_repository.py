from typing import Optional
from database.repositories.base_repository import BaseRepository
from database.models.genre import Genre
from database.db_context import DatabaseContext


class GenreRepository(BaseRepository[Genre]):
    def __init__(self, db_context: DatabaseContext):
        super().__init__(db_context, "genres", Genre)

    def get_by_name(self, name: str) -> Optional[Genre]:
        query = "SELECT * FROM genres WHERE name = ?"
        result = self.execute_custom_query(query, [name], fetch_one=True)
        return Genre.from_dict(dict(result)) if result else None