from typing import Optional
from database.repositories.base_repository import BaseRepository
from database.models.author import Author
from database.db_context import DatabaseContext


class AuthorRepository(BaseRepository[Author]):
    def __init__(self, db_context: DatabaseContext):
        super().__init__(db_context, "authors", Author)

    def get_by_name(self, name: str) -> Optional[Author]:
        query = "SELECT * FROM authors WHERE name LIKE ?"
        result = self.execute_custom_query(query, [f"%{name}%"], fetch_one=True)
        return Author.from_dict(dict(result)) if result else None