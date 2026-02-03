from typing import List, Optional
from database.repositories.base_repository import BaseRepository
from database.models.user import User
from database.db_context import DatabaseContext


class UserRepository(BaseRepository[User]):
    def __init__(self, db_context: DatabaseContext):
        super().__init__(db_context, "users", User)

    def get_by_username(self, username: str) -> Optional[User]:
        query = "SELECT * FROM users WHERE username = ?"
        result = self.execute_custom_query(query, [username], fetch_one=True)
        return User.from_dict(dict(result)) if result else None

    def get_by_id(self, id: int) -> Optional[User]:
        query = """
            SELECT u.*, 
                   GROUP_CONCAT(f.book_id) as favorite_ids
            FROM users u
            LEFT JOIN favorites f ON u.id = f.user_id
            WHERE u.id = ?
            GROUP BY u.id
        """
        result = self.execute_custom_query(query, [id], fetch_one=True)

        if result:
            result_dict = dict(result)
            favorite_ids = result_dict.get('favorite_ids', '').split(',') if result_dict.get('favorite_ids') else []
            result_dict['favorites'] = [int(fid) for fid in favorite_ids if fid]
            return User.from_dict(result_dict)
        return None

    def get_all(self) -> List[User]:
        query = """
            SELECT u.*, 
                   GROUP_CONCAT(f.book_id) as favorite_ids
            FROM users u
            LEFT JOIN favorites f ON u.id = f.user_id
            GROUP BY u.id
        """
        results = self.execute_custom_query(query)

        users = []
        for row in results:
            row_dict = dict(row)
            favorite_ids = row_dict.get('favorite_ids', '').split(',') if row_dict.get('favorite_ids') else []
            row_dict['favorites'] = [int(fid) for fid in favorite_ids if fid]
            users.append(User.from_dict(row_dict))

        return users