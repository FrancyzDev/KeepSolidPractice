from abc import ABC, abstractmethod
from typing import List, Optional, TypeVar, Generic, Type
from database.db_context import DatabaseContext

T = TypeVar('T')


class IRepository(Generic[T]):
    @abstractmethod
    def get_by_id(self, id: int) -> Optional[T]:
        pass

    @abstractmethod
    def get_all(self) -> List[T]:
        pass

    @abstractmethod
    def add(self, entity: T) -> T:
        pass

    @abstractmethod
    def update(self, entity: T) -> bool:
        pass

    @abstractmethod
    def delete(self, id: int) -> bool:
        pass


class BaseRepository(IRepository[T]):
    def __init__(self, db_context: DatabaseContext, table_name: str, entity_class: Type[T]):
        self._db_context = db_context
        self._table_name = table_name
        self._entity_class = entity_class

    def get_by_id(self, id: int) -> Optional[T]:
        query = f"SELECT * FROM {self._table_name} WHERE id = ?"
        result = self._db_context.execute_query(query, [id], fetch_one=True)
        return self._entity_class.from_dict(dict(result)) if result else None

    def get_all(self) -> List[T]:
        query = f"SELECT * FROM {self._table_name}"
        results = self._db_context.execute_query(query)
        return [self._entity_class.from_dict(dict(row)) for row in results]

    def add(self, entity: T) -> T:
        entity_dict = entity.to_dict()
        entity_dict.pop('id', None)  # Убираем id для автоинкремента

        columns = ', '.join(entity_dict.keys())
        placeholders = ', '.join(['?' for _ in entity_dict])
        values = list(entity_dict.values())

        query = f"INSERT INTO {self._table_name} ({columns}) VALUES ({placeholders})"
        entity_id = self._db_context.execute_query(query, values, return_lastrowid=True)

        if entity_id:
            entity.id = entity_id
        return entity

    def update(self, entity: T) -> bool:
        if not entity.id:
            return False

        entity_dict = entity.to_dict()
        entity_dict.pop('id', None)

        set_clause = ', '.join([f"{key} = ?" for key in entity_dict.keys()])
        values = list(entity_dict.values())
        values.append(entity.id)

        query = f"UPDATE {self._table_name} SET {set_clause} WHERE id = ?"
        self._db_context.execute_query(query, values)
        return True

    def delete(self, id: int) -> bool:
        query = f"DELETE FROM {self._table_name} WHERE id = ?"
        self._db_context.execute_query(query, [id])
        return True

    def execute_custom_query(self, query: str, params: tuple = (), fetch_one: bool = False):
        return self._db_context.execute_query(query, params, fetch_one=fetch_one)