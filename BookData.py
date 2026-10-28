from dataclasses import dataclass, field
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
    genre: list[str] = field(default_factory=list)
    author: list[str] = field(default_factory=list)
    editor: list[str] = field(default_factory=list)
    publisher: list[str] = field(default_factory=list)
    ratings: list[Rating] = field(default_factory=list)


