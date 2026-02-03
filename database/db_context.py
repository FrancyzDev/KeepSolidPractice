import sqlite3
from contextlib import contextmanager
from typing import Optional, List, Any


class DatabaseContext:
    def __init__(self, db_path: str = 'library.db'):
        self.db_path = db_path
        self._repositories = {}
        self._init_db()

    def _init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS genres (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS authors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    birth_date DATE NOT NULL
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author_id INTEGER NOT NULL,
                    publication_date DATE NOT NULL,
                    FOREIGN KEY (author_id) REFERENCES authors (id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS book_genres (
                    book_id INTEGER NOT NULL,
                    genre_id INTEGER NOT NULL,
                    PRIMARY KEY (book_id, genre_id),
                    FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE,
                    FOREIGN KEY (genre_id) REFERENCES genres (id) ON DELETE CASCADE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    book_id INTEGER NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                    FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE,
                    UNIQUE(user_id, book_id)
                )
            ''')

            conn.commit()

    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def execute_query(self, query: str, params: tuple = (),
                      fetch_one: bool = False, return_lastrowid: bool = False) -> Any:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)

            if return_lastrowid:
                result = cursor.lastrowid
            elif fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()

            conn.commit()
            return result

    def begin_transaction(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.isolation_level = None
        conn.execute("BEGIN")
        return conn

    def commit_transaction(self, conn):
        conn.execute("COMMIT")
        conn.close()

    def rollback_transaction(self, conn):
        conn.execute("ROLLBACK")
        conn.close()

    @property
    def genres(self):
        if 'genres' not in self._repositories:
            from database.repositories.genre_repository import GenreRepository
            self._repositories['genres'] = GenreRepository(self)
        return self._repositories['genres']

    @property
    def authors(self):
        if 'authors' not in self._repositories:
            from database.repositories.author_repository import AuthorRepository
            self._repositories['authors'] = AuthorRepository(self)
        return self._repositories['authors']

    @property
    def books(self):
        if 'books' not in self._repositories:
            from database.repositories.book_repository import BookRepository
            self._repositories['books'] = BookRepository(self)
        return self._repositories['books']

    @property
    def users(self):
        if 'users' not in self._repositories:
            from database.repositories.user_repository import UserRepository
            self._repositories['users'] = UserRepository(self)
        return self._repositories['users']

    @property
    def favorites(self):
        if 'favorites' not in self._repositories:
            from database.repositories.favorite_repository import FavoriteRepository
            self._repositories['favorites'] = FavoriteRepository(self)
        return self._repositories['favorites']

    def seed_database(self):
        count = self.execute_query("SELECT COUNT(*) FROM genres", fetch_one=True)[0]

        if count == 0:
            initial_data = [
                ("INSERT INTO genres (name) VALUES (?)",
                 [("Fantasy",), ("Horror",), ("Romance",), ("Adventure",), ("Fairy Tale",)]),
                ("INSERT INTO authors (name, birth_date) VALUES (?, ?)", [("Stephen King", "1947-09-21")]),
                ("INSERT INTO users (username, password) VALUES (?, ?)",
                 [("testusername1", "testpassword1"), ("testusername2", "testpassword2")]),
            ]

            with self.get_connection() as conn:
                cursor = conn.cursor()

                for query, data in initial_data:
                    cursor.executemany(query, data)

                cursor.execute("INSERT INTO books (title, author_id, publication_date) VALUES (?, ?, ?)",
                               ("The Shining", 1, "1977-01-28"))
                cursor.execute("INSERT INTO books (title, author_id, publication_date) VALUES (?, ?, ?)",
                               ("It", 1, "1986-06-27"))

                cursor.executemany("INSERT INTO book_genres (book_id, genre_id) VALUES (?, ?)",
                                   [(1, 2), (2, 2)])

                cursor.executemany("INSERT INTO favorites (user_id, book_id) VALUES (?, ?)",
                                   [(1, 1), (1, 2), (2, 2)])

                conn.commit()