import datetime
import sqlite3
import json
import uuid

from .author import Author
from .book import Book
from .favorite import Favorite
from .genre import Genre
from .user import User

# INITIALIZE
def init_database_with_data():
    with sqlite3.connect("./library.db") as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='books'")
        books_table_exists = cursor.fetchone() is not None

        if books_table_exists:
            cursor.execute("SELECT COUNT(*) FROM books")
            book_count = cursor.fetchone()[0]

            if book_count > 0:
                return False

        conn.execute("PRAGMA foreign_keys = ON")

        conn.execute('''
            CREATE TABLE IF NOT EXISTS genres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        ''')

        conn.execute('''
            CREATE TABLE IF NOT EXISTS authors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                birth_date DATE
            )
        ''')

        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                email TEXT UNIQUE,
                role TEXT NOT NULL DEFAULT 'user',
                token TEXT NOT NULL
            )
        ''')

        conn.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genres TEXT, -- JSON массив с ID жанров
                authors TEXT, -- JSON массив с ID авторов
                publication_date DATE
            )
        ''')

        conn.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE,
                UNIQUE(user_id, book_id)
            )
        ''')

        conn.execute("CREATE INDEX IF NOT EXISTS idx_favorites_user ON favorites(user_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_favorites_book ON favorites(book_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_books_title ON books(title)")

        cursor.execute("SELECT COUNT(*) FROM genres")
        genre_count = cursor.fetchone()[0]

        if genre_count == 0:
            genres = [
                ("Фантастика",),
                ("Детектив",),
                ("Роман",),
                ("Фэнтези",),
                ("Научная литература",),
                ("Биография",),
                ("Исторический",),
                ("Ужасы",),
                ("Триллер",),
                ("Классика",),
            ]
            conn.executemany("INSERT INTO genres (name) VALUES (?)", genres)

            authors = [
                ("Аркадий Стругацкий", "1925-08-28"),
                ("Борис Стругацкий", "1933-04-15"),
                ("Джоан Роулинг", "1965-07-31"),
                ("Дэн Браун", "1964-06-22"),
                ("Агата Кристи", "1890-09-15"),
                ("Лев Толстой", "1828-09-09"),
                ("Фёдор Достоевский", "1821-11-11"),
                ("Александр Пушкин", "1799-06-06"),
                ("Стивен Кинг", "1947-09-21"),
                ("Айзек Азимов", "1920-01-02"),
                ("Джордж Оруэлл", "1903-06-25"),
            ]
            conn.executemany("INSERT INTO authors (name, birth_date) VALUES (?, ?)", authors)

            users = [
                ("admin", "admin123", "admin@library.com", "admin", "test1"),
                ("ivan", "ivan123", "ivan@mail.com", "user", "test2"),
                ("maria", "maria456", "maria@mail.com", "user", "test3"),
                ("sergey", "sergey789", "sergey@mail.com", "user", "test4"),
            ]
            conn.executemany("INSERT INTO users (username, password, email, role, token) VALUES (?, ?, ?, ?, ?)", users)

            books = [
                ("Пикник на обочине", "1, 10", "1, 2", "1972-01-01"),
                ("Гарри Поттер и философский камень", "4", "3", "1997-06-26"),
                ("Код да Винчи", "9", "3", "2003-03-18"),
                ("Убийство в Восточном экспрессе", "2", "4", "1934-01-01"),
                ("Война и мир", "3, 7", "5", "1869-01-01"),
                ("Преступление и наказание", "3", "6", "1866-01-01"),
                ("Евгений Онегин", "3, 10", "7", "1833-01-01"),
                ("Оно", "8", "8", "1986-09-15"),
                ("Я, робот", "1, 5", "9", "1950-12-02"),
                ("1984", "1, 3", "10", "1949-06-08"),
                ("Трудно быть богом", "1", "1, 2", "1964-01-01"),
                ("Гарри Поттер и Тайная комната", "4", "3", "1998-07-02"),
                ("Ангелы и демоны", "9", "3", "2000-05-01"),
            ]
            conn.executemany(
                "INSERT INTO books (title, genres, authors, publication_date) VALUES (?, ?, ?, ?)",
                books
            )

            favorites = [
                (1, 1),
                (1, 3),
                (2, 2),
                (2, 5),
                (3, 1),
                (3, 4),
                (3, 8),
                (4, 10),
                (4, 6),
            ]
            conn.executemany(
                "INSERT INTO favorites (user_id, book_id) VALUES (?, ?)",
                favorites
            )

            conn.commit()
            print("База данных успешно инициализирована и заполнена начальными данными!")
            return True
        else:
            print("База данных уже содержит данные. Пропускаем заполнение.")
            return False

# GENRES
def get_specify_genre(genre_id: int):
    with sqlite3.connect("./library.db") as conn:
        genre = conn.execute("SELECT * FROM genres WHERE id = ?", (genre_id,)).fetchone()
        if genre:
            return Genre.from_dict({"id": genre[0], "name": genre[1]})

def get_all_genres():
    with sqlite3.connect("./library.db") as conn:
        return [Genre.from_dict({"id": genre[0], "name": genre[1]}) for genre in conn.execute("SELECT * FROM genres").fetchall()]

# AUTHORS
def get_specify_author(author_id: int):
    with sqlite3.connect("./library.db") as conn:
        author = conn.execute("SELECT * FROM authors WHERE id = ?", (author_id,)).fetchone()
        if author:
            return Author.from_dict({"id": author[0], "name": author[1], "birth_date": author[2]})

def get_all_authors():
    with sqlite3.connect("./library.db") as conn:
        return [Author.from_dict({"id": author[0], "name": author[1], "birth_date": author[2]}) for author in conn.execute("SELECT * FROM authors").fetchall()]

# USERS
def get_specify_user(user_id: int):
    with sqlite3.connect("./library.db") as conn:
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if user:
            return User.from_dict({"id": user[0], "username": user[1], "password": user[2], "email": user[3], "role": user[4], "token": user[5]})

def get_all_users():
    with sqlite3.connect("./library.db") as conn:
        return [User.from_dict({"id": user[0], "username": user[1], "password": user[2], "email": user[3], "role": user[4], "token": user[5]}) for user in conn.execute("SELECT * FROM users").fetchall()]

def get_user_by_email(email):
    with sqlite3.connect("./library.db") as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user:
            return User.from_dict({"id": user[0], "username": user[1], "password": user[2], "email": user[3], "role": user[4], "token": user[5]})

def get_user_by_username(username):
    with sqlite3.connect("./library.db") as conn:
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user:
            return User.from_dict({"id": user[0], "username": user[1], "password": user[2], "email": user[3], "role": user[4], "token": user[5]})


def get_user_by_token(token):
    with sqlite3.connect("./library.db") as conn:
        user = conn.execute("SELECT * FROM users WHERE token = ?", (token,)).fetchone()
        if user:
            return User.from_dict({"id": user[0], "username": user[1], "password": user[2], "email": user[3], "role": user[4], "token": user[5]})

def add_user(user: User):
    with sqlite3.connect("./library.db") as conn:
        new_token = str(uuid.uuid4()).replace('-', '')
        cursor = conn.execute("INSERT INTO users (username, email, password, role, token) VALUES(?, ?, ?, ?, ?)", (user.username, user.email, user.password, user.role, new_token))
        conn.commit()
        return {
            "id": cursor.lastrowid,
            "username": user.username,
            "password": user.password,
            "email": user.email,
            "role": user.role,
            "token": new_token
        }

# Favorites
def get_favorite(user_id, book_id):
    with sqlite3.connect("./library.db") as conn:
        return conn.execute("SELECT * FROM favorites WHERE user_id = ? AND book_id = ?", (user_id, book_id)).fetchone()


def get_favorites_by_user_id(user_id):
    with sqlite3.connect("./library.db") as conn:
        return [Book.from_dict({"id": book[0], "title": book[1], "genres": [get_specify_genre(genre_id).name for genre_id in book[2].split(", ")], "authors": [get_specify_author(author_id).name for author_id in book[3].split(", ")], "publication_date": book[4]}) for book in conn.execute("SELECT B.id, B.title, B.genres, B.authors, B.publication_date FROM favorites AS F JOIN users AS U ON F.user_id = U.id JOIN books as B ON F.book_id = B.id WHERE U.id = ?", (user_id,)).fetchall()]


def add_to_favorite(favorite: Favorite):
    with sqlite3.connect("./library.db") as conn:
        cursor = conn.execute("INSERT INTO favorites (user_id, book_id) VALUES(?, ?)", (favorite.user_id, favorite.book_id))
        conn.commit()
        return {
            "id": cursor.lastrowid,
            "user_id": favorite.user_id,
            "book_id": favorite.book_id
        }

def delete_from_favorite(favorite: Favorite):
    with sqlite3.connect("./library.db") as conn:
        conn.execute("DELETE FROM favorites WHERE id = ?", (favorite.id,))
        conn.commit()


# Books
def get_specify_book(book_id: int):
    with sqlite3.connect("./library.db") as conn:
        book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if book:
            return Book.from_dict({
                "id": book[0],
                "title": book[1],
                "genres": [get_specify_genre(genre_id).name for genre_id in book[2].split(", ")],
                "authors": [get_specify_author(author_id).name for author_id in book[3].split(", ")],
                "publication_date": book[4]
            })


def get_all_books():
    with sqlite3.connect("./library.db") as conn:
        return [Book.from_dict({"id": book[0], "title": book[1], "genres": [get_specify_genre(genre_id).name for genre_id in book[2].split(", ")], "authors": [get_specify_author(author_id).name for author_id in book[3].split(", ")], "publication_date": book[4]}) for book in conn.execute("SELECT * FROM books").fetchall()]

def add_book_to_db(book: Book):
    with sqlite3.connect("./library.db") as conn:
        cursor = conn.execute("INSERT INTO books (title, genres, authors, publication_date) VALUES(?, ?, ?, ?)", (book.title, book.genre_ids, book.author_ids, book.publication_date))
        conn.commit()
        return {
            "id": cursor.lastrowid,
            "title": book.title,
            "genres": [genre_id for genre_id in book.genre_ids.split(", ")],
            "authors": [author_id for author_id in book.author_ids.split(", ")],
            "publication_date": book.publication_date
        }

def delete_book_from_db(book: Book):
    with sqlite3.connect("./library.db") as conn:
        conn.execute("DELETE FROM books WHERE id = ?", (book.id,))
        conn.commit()