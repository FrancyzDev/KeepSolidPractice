class User:
    def __init__(self,  user_id: str, login: str, password: str, favorite_books: list[int]):
        self.id = user_id
        self.login = login
        self.password = password
        self.favorite_books = favorite_books

print(f"Module {__name__} imported")
