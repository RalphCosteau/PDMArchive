from dataclasses import dataclass
import datetime

from psycopg.rows import T


@dataclass
class Rating:
    user: str
    stars: float

def display_rating(rating: Rating) -> str:
    return f"{rating.user}: {rating.stars} stars"


@dataclass(init=True) 
class Book:
    isbn: int
    length: int
    title: str
    audience: str
    release_date: str
    genre: list[str] = []
    author: list[str] = []
    editor: list[str] = []
    publisher: list[str] = []
    ratings: list[Rating] = []


