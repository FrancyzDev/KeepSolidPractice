import datetime

class Book:
    def __init__(self, book_id: int, title: str, genres: list[int], authors: list[int], released_date: datetime.datetime):
        self.book_id = book_id
        self.title = title
        self.genres = genres
        self.authors = authors
        self.released_date = released_date

print(f"Module {__name__} imported")
