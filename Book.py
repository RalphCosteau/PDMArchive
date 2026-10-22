from dataclasses import dataclass
import datetime

@dataclass
class Rating:
    user: str
    stars: float


@dataclass 
class Book:
    isbn: int
    length: int
    title: str
    audience: str
    genre: str
    release_date: str
    author: list[str]
    editor: list[str]
    publisher: list[str]
    ratings: list[Rating]


