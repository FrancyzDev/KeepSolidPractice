from flask import Flask, jsonify, request
from database.db_context import DatabaseContext
from datetime import datetime

app = Flask(__name__)
admin_token = "test"

db_context = DatabaseContext()
db_context.seed_database()

@app.route("/genre/<int:genre_id>")
def get_genre(genre_id):
    genre = db_context.genres.get_by_id(genre_id)
    if genre:
        return jsonify(genre.to_dict())
    return jsonify({"error": f"This genre doesn't exist"}), 404


@app.route("/genres")
def get_genres():
    genres = db_context.genres.get_all()
    return jsonify([genre.to_dict() for genre in genres])


@app.route("/author/<int:author_id>")
def get_author(author_id):
    author = db_context.authors.get_by_id(author_id)
    if author:
        return jsonify(author.to_dict())
    return jsonify({"error": f"This author doesn't exist"}), 404


@app.route("/authors")
def get_authors():
    authors = db_context.authors.get_all()
    return jsonify([author.to_dict() for author in authors])


@app.route("/user/<int:user_id>")
def get_user(user_id):
    user = db_context.users.get_by_id(user_id)
    if user:
        return jsonify(user.to_public_dict())
    return jsonify({"error": f"This user doesn't exist"}), 404


@app.route("/users")
def get_users():
    users = db_context.users.get_all()
    return jsonify([user.to_public_dict() for user in users])


@app.route("/book/<int:book_id>")
def get_book(book_id):
    book = db_context.books.get_by_id(book_id)
    if book:
        return jsonify(book.to_dict())
    return jsonify({"error": "This book doesn't exist"}), 404


@app.route("/books")
def get_all_books():
    books = db_context.books.get_all()
    return jsonify([book.to_dict() for book in books])


@app.route("/user/<int:user_id>/favorites")
def get_favorites_by_user_id(user_id):
    favorites = db_context.favorites.get_by_user_id(user_id)
    favorites_with_details = []
    for fav in favorites:
        book = db_context.books.get_by_id(fav.book_id)
        if book:
            fav_dict = fav.to_dict()
            fav_dict['book_title'] = book.title
            favorites_with_details.append(fav_dict)

    return jsonify(favorites_with_details)


@app.route("/favorites")
def get_all_favorites():
    favorites = db_context.favorites.get_all()
    favorites_with_details = []
    for fav in favorites:
        book = db_context.books.get_by_id(fav.book_id)
        user = db_context.users.get_by_id(fav.user_id)
        if book and user:
            fav_dict = fav.to_dict()
            fav_dict['book_title'] = book.title
            fav_dict['username'] = user.username
            favorites_with_details.append(fav_dict)

    return jsonify(favorites_with_details)


@app.route("/book", methods=["POST"])
def create_book():
    if not request.json:
        return jsonify({"error": "No data provided"}), 400

    data = request.json
    required_fields = ['title', 'author_id', 'publication_date', 'genres']
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing field: {field}"}), 400

    from database.models.book import Book
    book = Book(
        title=data['title'],
        author_ids=[data['author_id']],
        genre_ids=data['genres'],
        publication_date=datetime.strptime(data['publication_date'], '%Y-%m-%d')
    )

    saved_book = db_context.books.add(book)
    return jsonify(saved_book.to_dict()), 201


@app.route("/user/<int:user_id>/favorite/<int:book_id>", methods=["POST"])
def add_favorite(user_id, book_id):
    user = db_context.users.get_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    book = db_context.books.get_by_id(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404

    if db_context.favorites.is_favorite(user_id, book_id):
        return jsonify({"error": "Book already in favorites"}), 400

    from database.models.favorite import Favorite
    favorite = Favorite(user_id=user_id, book_id=book_id)
    saved_favorite = db_context.favorites.add(favorite)

    return jsonify({"message": "Book added to favorites", "favorite": saved_favorite.to_dict()}), 201


@app.route("/user/<int:user_id>/favorite/<int:book_id>", methods=["DELETE"])
def remove_favorite(user_id, book_id):
    favorites = db_context.favorites.get_by_user_id(user_id)
    favorite_to_delete = None

    for fav in favorites:
        if fav.book_id == book_id:
            favorite_to_delete = fav
            break

    if not favorite_to_delete:
        return jsonify({"error": "Favorite not found"}), 404

    db_context.favorites.delete(favorite_to_delete.id)
    return jsonify({"message": "Book removed from favorites"}), 200


@app.route("/transfer-favorites/<int:from_user_id>/<int:to_user_id>", methods=["POST"])
def transfer_favorites(from_user_id, to_user_id):
    conn = db_context.begin_transaction()

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT book_id FROM favorites WHERE user_id = ?", [from_user_id])
        from_favorites = cursor.fetchall()

        for fav in from_favorites:
            book_id = fav[0]
            cursor.execute("SELECT id FROM favorites WHERE user_id = ? AND book_id = ?",
                           [to_user_id, book_id])
            if not cursor.fetchone():
                cursor.execute("INSERT INTO favorites (user_id, book_id) VALUES (?, ?)",
                               [to_user_id, book_id])

        db_context.commit_transaction(conn)
        return jsonify({"message": "Favorites transferred successfully"}), 200

    except Exception as e:
        db_context.rollback_transaction(conn)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)