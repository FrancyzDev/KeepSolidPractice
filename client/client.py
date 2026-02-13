import datetime

import requests
import json

def add_book(token, title, genre_ids, author_ids, publication_date):
    with requests.put(url="http://127.0.0.1:5000/book", headers={"Authorization": token}, json={"title": title, "genre_ids": genre_ids, "author_ids": author_ids, "publication_date": publication_date}) as response:
        print(response.text)

def delete_book(token, book_id):
    with requests.delete(url=f"http://127.0.0.1:5000/book", headers={"Authorization": token}, json={"book_id": book_id}) as response:
        print(response.text)

def add_to_favorite(token, book_id):
    with requests.put(url=f"http://127.0.0.1:5000/books/{book_id}/favorite", headers={"Authorization": token}) as response:
        print(json.loads(response.text))

def delete_from_favorite(token, book_id):
    with requests.delete(url=f"http://127.0.0.1:5000/books/{book_id}/favorite", headers={"Authorization": token}) as response:
        print(json.loads(response.text))

def login(email, password):
    with requests.post(url=f"http://127.0.0.1:5000/user/login", json={"email": email, "password": password}) as response:
        print(json.loads(response.text))

def register(username, email, password):
    with requests.post(url=f"http://127.0.0.1:5000/user/register", json={"username": username, "email": email, "password": password}) as response:
        print(response.text)


def get_csv_export(token):
    with requests.post(url="http://127.0.0.1:5000/books/export", headers={"Authorization": token}) as response:
        with open('export.csv', "wb") as f:
            return f.write(response.content)

get_csv_export("test1")
