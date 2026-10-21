from dataclasses import dataclass

@dataclass 
class Book:
    isbn: int
    length: int
    title: str
    audience: str
    release_date: str
    author: list[str]
    editor: list[str]
    publisher: list[str]


