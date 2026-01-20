import datetime

class Author:
    def __init__(self, author_id: int, name: str, birth_date: datetime.datetime):
        self.id = author_id
        self.name = name
        self.birth_date = birth_date

print(f"Module {__name__} imported")

