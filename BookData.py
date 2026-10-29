from dataclasses import dataclass, field
import datetime
from operator import le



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
<<<<<<< HEAD
    ratings: list[Rating] = field(default_factory=list)

def format_book_member_list(member : list[str]) -> str:
    member_string = f"{member}"
    member_string = member_string[1:len(member_string) - 1]
    member_string = member_string.replace("'", "")
    if(len(member_string) > 30):
        member_string = member_string[:27] + "..."
    return member_string

def format_book_entry(book : Book) -> str:
    genre = format_book_member_list(book.genre)
    author = format_book_member_list(book.author)
    publisher = format_book_member_list(book.publisher)

    #       isbn    title  release date  genre  author publisher
    return f"{book.isbn}    {book.title:<32.32}    {book.release_date:<10.10}    {genre:<32.32}    {author:<32.32}    {publisher:<32.32}"

def view_book(book : Book) -> str:
    string = f"ISBN:          {book.isbn}\n"
    string += f"Title:         {book.title}\n"
    string += f"Release Date:  {book.release_date}\n"
    string += f"Length:        {book.length}\n"
    string += f"Audience:      {book.audience}\n"
    string += "Genre(s):      "
    for genre in book.genre:
        string += f"{genre}, "
    string = string[:len(string) - 2] + "\nAuthor(s):     "
    for author in book.author:
        string += f"{author}, "
    string = string[:len(string) - 2] + "\nPublisher(s):  "
    for publisher in book.publisher:
        string += f"{publisher}, "
    string = string[:len(string) - 2] + "\nEditors(s):    "
    for editor in book.editor:
        string += f"{editor}, "
    string = string[:len(string) - 2] + "\n"
    average = 0
    if(len(book.ratings) > 0):
        for rating in book.ratings:
            average += rating.stars
        average /= len(book.ratings)
    string += f"Average Rating: {average} and Number of Ratings: {len(book.ratings)}"


    return string

print(view_book(Book(1234567890, 1000, "Lorem Ipsum dolor sit amet lorem ipsum", "Young Adults", "2026-10-28", ["sci-fi", "fiction", "romance"], ["John Doe", "Jane Doe", "John Smith"], publisher=["penguin publishing", "scholastic publishing"])))


=======
    ratings: list[Rating] = field(default_factory=list)
>>>>>>> cc637681f93b0e09dc4e3c8ccd14a347efc605b7
