from typing import List, Optional
from database.repositories.base_repository import BaseRepository
from database.models.book import Book
from database.db_context import DatabaseContext


class BookRepository(BaseRepository[Book]):
    def __init__(self, db_context: DatabaseContext):
        super().__init__(db_context, "books", Book)

    def get_by_id(self, id: int) -> Optional[Book]:
        query = """
            SELECT b.*, 
                   GROUP_CONCAT(bg.genre_id) as genre_ids,
                   GROUP_CONCAT(b.author_id) as author_ids
            FROM books b
            LEFT JOIN book_genres bg ON b.id = bg.book_id
            WHERE b.id = ?
            GROUP BY b.id
        """
        result = self.execute_custom_query(query, [id], fetch_one=True)

        if result:
            result_dict = dict(result)
            genre_ids = result_dict.get('genre_ids', '').split(',') if result_dict.get('genre_ids') else []
            author_ids = result_dict.get('author_ids', '').split(',') if result_dict.get('author_ids') else []

            result_dict['genre_ids'] = [int(gid) for gid in genre_ids if gid]
            result_dict['author_ids'] = [int(aid) for aid in author_ids if aid]

            return Book.from_dict(result_dict)
        return None

    def get_all(self) -> List[Book]:
        query = """
            SELECT b.*, 
                   GROUP_CONCAT(bg.genre_id) as genre_ids,
                   GROUP_CONCAT(b.author_id) as author_ids
            FROM books b
            LEFT JOIN book_genres bg ON b.id = bg.book_id
            GROUP BY b.id
        """
        results = self.execute_custom_query(query)

        books = []
        for row in results:
            row_dict = dict(row)
            # Преобразуем строки с ID в списки
            genre_ids = row_dict.get('genre_ids', '').split(',') if row_dict.get('genre_ids') else []
            author_ids = row_dict.get('author_ids', '').split(',') if row_dict.get('author_ids') else []

            row_dict['genre_ids'] = [int(gid) for gid in genre_ids if gid]
            row_dict['author_ids'] = [int(aid) for aid in author_ids if aid]

            books.append(Book.from_dict(row_dict))

        return books

    def add(self, entity: Book) -> Book:
        book_dict = entity.to_dict()
        genre_ids = book_dict.pop('genres', [])
        author_ids = book_dict.pop('authors', [])

        columns = ', '.join(book_dict.keys())
        placeholders = ', '.join(['?' for _ in book_dict])
        values = list(book_dict.values())

        query = f"INSERT INTO books ({columns}) VALUES ({placeholders})"
        book_id = self._db_context.execute_query(query, values, return_lastrowid=True)

        if book_id:
            entity.id = book_id

            # Добавляем связи с жанрами
            for genre_id in genre_ids:
                query = "INSERT INTO book_genres (book_id, genre_id) VALUES (?, ?)"
                self._db_context.execute_query(query, [book_id, genre_id])

            # Добавляем связи с авторами (в данном случае один автор)
            for author_id in author_ids:
                query = "UPDATE books SET author_id = ? WHERE id = ?"
                self._db_context.execute_query(query, [author_id, book_id])

        return entity

    def get_by_genre(self, genre_id: int) -> List[Book]:
        query = """
            SELECT b.*, 
                   GROUP_CONCAT(bg.genre_id) as genre_ids,
                   GROUP_CONCAT(b.author_id) as author_ids
            FROM books b
            JOIN book_genres bg ON b.id = bg.book_id
            WHERE bg.genre_id = ?
            GROUP BY b.id
        """
        results = self.execute_custom_query(query, [genre_id])

        books = []
        for row in results:
            row_dict = dict(row)
            genre_ids = row_dict.get('genre_ids', '').split(',') if row_dict.get('genre_ids') else []
            author_ids = row_dict.get('author_ids', '').split(',') if row_dict.get('author_ids') else []

            row_dict['genre_ids'] = [int(gid) for gid in genre_ids if gid]
            row_dict['author_ids'] = [int(aid) for aid in author_ids if aid]

            books.append(Book.from_dict(row_dict))

        return books