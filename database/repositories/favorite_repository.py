from typing import List
from database.repositories.base_repository import BaseRepository
from database.models.favorite import Favorite
from database.db_context import DatabaseContext


class FavoriteRepository(BaseRepository[Favorite]):
    def __init__(self, db_context: DatabaseContext):
        super().__init__(db_context, "favorites", Favorite)

    def get_by_user_id(self, user_id: int) -> List[Favorite]:
        query = "SELECT * FROM favorites WHERE user_id = ?"
        results = self.execute_custom_query(query, [user_id])
        return [Favorite.from_dict(dict(row)) for row in results]

    def get_by_book_id(self, book_id: int) -> List[Favorite]:
        query = "SELECT * FROM favorites WHERE book_id = ?"
        results = self.execute_custom_query(query, [book_id])
        return [Favorite.from_dict(dict(row)) for row in results]

    def is_favorite(self, user_id: int, book_id: int) -> bool:
        query = "SELECT id FROM favorites WHERE user_id = ? AND book_id = ?"
        result = self.execute_custom_query(query, [user_id, book_id], fetch_one=True)
        return result is not None