from dataclasses import dataclass, field
from BookData import Book

@dataclass
class Collection:
    id: int
    name: str
    owner_username: str
    books: list[Book] = field(default_factory=list)
