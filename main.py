from flask import Flask, jsonify, request
import csv
from database.crud import *

app = Flask(__name__)
admin_token = "test"

init_database_with_data()

@app.route("/genre/<int:genre_id>")
def get_genre(genre_id):
    genre = get_specify_genre(genre_id)
    if genre:
        return jsonify(genre.to_dict())
    return jsonify({"error": f"This genre doesn't exist"}), 404


@app.route("/genres")
def get_genres():
    genres = get_all_genres()
    return jsonify([genre.to_dict() for genre in genres])


@app.route("/author/<int:author_id>")
def get_author(author_id):
    author = get_specify_author(author_id)
    if author:
        return jsonify(author.to_dict())
    return jsonify({"error": f"This author doesn't exist"}), 404


@app.route("/authors")
def get_authors():
    authors = get_all_authors()
    return jsonify([author.to_dict() for author in authors])


@app.route("/user/<int:user_id>")
def get_user(user_id):
    user = get_specify_user(user_id)
    if user:
        return jsonify(user.to_public_dict())
    return jsonify({"error": f"This user doesn't exist"}), 404

@app.route("/user/register", methods=["POST"])
def register_user():
    data = request.json
    username, email, password = data.get("username"), data.get("email"), data.get("password")
    if not username or not email or not password:
        return jsonify({"error": "Not enough arguments"}), 404
    if get_user_by_email(email=email):
        return jsonify({"error": f"User with this email is already exist"}), 404
    if  get_user_by_username(username):
        return jsonify({"error": f"User with this username is already exist"}), 404
    new_user = add_user(User(username=username, email=email, password=password, role="user"))
    return jsonify({"message": "New user successfully registered", "user": new_user})


@app.route("/user/login", methods=["POST"])
def login_user():
    data = request.json
    email, password = data.get("email"), data.get("password")
    if not email or not password:
        return jsonify({"error": "Not enough arguments"}), 404
    user = get_user_by_email(email=email)
    if user:
        return jsonify(user.to_dict())
    return jsonify({"error": f"This user doesn't exist"}), 404

@app.route("/users")
def get_users():
    users = get_all_users()
    return jsonify([user.to_public_dict() for user in users])


@app.route("/book/<int:book_id>")
def get_book(book_id):
    book = get_specify_book(book_id)
    if book:
        return jsonify(book.to_dict())
    return jsonify({"error": "This book doesn't exist"}), 404


@app.route("/books")
def get_books():
    books = get_all_books()
    return jsonify([book.to_dict() for book in books])


@app.route("/user/<int:user_id>/favorites")
def get_favorites_by_specify_user(user_id):
    favorites = get_favorites_by_user_id(user_id)
    return jsonify({"favorites": favorites})

@app.route("/book", methods=["PUT"])
def add_book():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "No authorization token provided"}), 401
    user = get_user_by_token(token)
    if not user:
        return jsonify({"error": "Invalid token"}), 401
    if user.role != "admin":
        return jsonify({"error": "You don't have enough permission"}), 403
    data = request.json
    title, genre_ids, author_ids, publication_date = data.get("title"), data.get("genre_ids"), data.get("author_ids"), data.get("publication_date")
    book = Book(title=title, genre_ids=genre_ids, author_ids=author_ids, publication_date=publication_date)
    add_book_to_db(book)
    return jsonify({"message": "Book added"}), 201

@app.route("/book", methods=["DELETE"])
def remove_book():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "No authorization token provided"}), 401
    user = get_user_by_token(token)
    if not user:
        return jsonify({"error": "Invalid token"}), 401
    if user.role != "admin":
        return jsonify({"error": "You don't have enough permission"}), 403
    data = request.json
    book_id = data.get("book_id")
    if not book_id:
        return jsonify({"error": "Incorrect arguments"}), 404
    if not get_specify_book(book_id):
        return jsonify({"error": "Book not found"}), 404
    book_to_delete = Book(id=book_id)
    delete_book_from_db(book_to_delete)
    return jsonify({"message": "Book deleted"}), 200

@app.route("/books/<int:book_id>/favorite", methods=["PUT"])
def add_favorite(book_id):
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "No authorization token provided"}), 401
    user = get_user_by_token(token)
    if not user:
        return jsonify({"error": "Invalid token"}), 401
    if not get_favorite(user.id, book_id):
        favorite = Favorite(user_id=user.id, book_id=book_id)
        add_to_favorite(favorite)
        return jsonify({"message": "Book added to favorites"}), 201
    else:
        return jsonify({"error": "This favorite already exist"}), 404

@app.route("/books/<int:book_id>/favorite", methods=["DELETE"])
def remove_favorite(book_id):
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "No authorization token provided"}), 401
    user = get_user_by_token(token)
    if not user:
        return jsonify({"error": "Invalid token"}), 401
    favorite_to_delete_data = get_favorite(user.id, book_id)
    if not favorite_to_delete_data:
        return jsonify({"error": "Favorite not found"}), 404
    favorite_to_delete = Favorite(id=favorite_to_delete_data[0], user_id=favorite_to_delete_data[1], book_id=favorite_to_delete_data[2])
    delete_from_favorite(favorite_to_delete)
    return jsonify({"message": "Book removed from favorites"}), 200

@app.route("/books/export", methods=["POST"])
def get_export():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "No authorization token provided"}), 401
    user = get_user_by_token(token)
    if not user:
        return jsonify({"error": "Invalid token"}), 401
    if user.role != "admin":
        return jsonify({"error": "You don't have enough permission"}), 403
    with open('books.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["id"] + ["title"] + ["genre_ids"] + ["author_ids"] + ["publication_date"])
        writer.writerows([book.to_dict().values() for book in get_all_books()])
    with open('books.csv', "rb") as f:
        return f.read(), 200

if __name__ == "__main__":
    app.run(debug=True)