from enum import Enum
import Book
import datetime

class SearchType(Enum):
    TITLE = 0
    AUTHOR = 1
    PUBLISHER = 2
    GENRE = 3
    RELEASE_DATE = 4

def search_user(email, cursor):
    cursor.execute('SELECT username FROM "user" WHERE email LIKE %s%', (email,))
    row = cursor.fetchALL()
    if row:
        return row
    else:
        return None

def follow_user(follower, followee, cursor):
    cursor.execute('INSERT INTO "follows" (follower, following) VALUES (%s, %s)', (follower, followee))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        return True
    else:
        return False
def unfollow_user(follower, followee, cursor):
    cursor.execute('DELETE FROM "follows" WHERE follower = %s AND following = %s', (follower, followee))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        return True
    else:
        return False

def rate_book(isbn, username, stars, cursor):
    cursor.execute('INSERT INTO "ratings" (isbn, username, stars) VALUES (%s, %s, %s)', (isbn, username, stars))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        return True
    else:
        return False

def get_ratings(cursor, isbn):
    cursor.execute('SELECT username, stars FROM ratings WHERE isbn = %s', (isbn,))
    rows = cursor.fetchall()
    ratings = [Book.Rating(user=row[0], stars=row[1]) for row in rows]
    return ratings
def sort_books(books, sort_type, asc):
    if sort_type == "generic":
        books.sort(key=lambda x: (x.title, datetime.datetime.strptime(x.release_date, "%Y-%m-%d")), reverse=asc)
    elif sort_type == "title":
        books.sort(key=lambda x: x.title, reverse=asc)
    elif sort_type == "release_year":
        books.sort(key=lambda x: datetime.datetime.year(datetime.datetime.strptime(x.release_date, "%Y-%m-%d")))
    elif sort_type == "publisher":
        books.sort(key=lambda x: x.publisher[0], reverse=asc)
    elif sort_type == "genre":
        books.sort(key=lambda x: x.genre, reverse=asc)
    return books


def populate_book(i,cursor) -> Book:
    length, audience, release_date,genre, authors, editors, publishers,ratings,title, isbn = i 
    cursor.execute('SELECT * FROM book WHERE isbn = %s;', (isbn,))
    row = cursor.fetchone()
    if row:
        release_date = row[1].strftime("%Y-%m-%d")
        audience = row[2]
        title = row[3]
        length = row[4]
 
    else:
        return None
    cursor.execute('SELECT genre FROM genre WHERE genreID in (SELECT genreID FROM book_genres WHERE isbn = %s) ', (isbn,))
    row = cursor.fetchone()
    if row:
        genre = row[0]
    else:
        genre = None
    cursor.execute('SELECT contributor FROM contributors WHERE contributor_id IN (SELECT authors FROM authors WHERE isbn = %s) ', (isbn,))
    authors = cursor.fetchall()
    cursor.execute('SELECT contributor FROM contributors WHERE contributor_id IN (SELECT editor FROM edits WHERE isbn = %s) ', (isbn,))
    editors = cursor.fetchall()
    cursor.execute('SELECT contributor FROM contributors WHERE contributor_id IN (SELECT publisher FROM publishes WHERE isbn = %s) ', (isbn,))
    publishers = cursor.fetchall()
    ratings = get_ratings(cursor, isbn)

    return Book(isbn, length, title, audience, genre,release_date, authors, editors, publishers, ratings)

def search_books(search_type: SearchType, search_value: str, cursor):
    books = []
    if search_type == SearchType.TITLE:
        cursor.execute("SELECT isbn FROM book WHERE title LIKE '%s%' ", (search_value,))
    elif search_type == SearchType.AUTHOR:
        cursor.execute("SELECT isbn FROM book WHERE isbn IN (SELECT isbn FROM authors WHERE contributor_id IN (SELECT contributor_id FROM contributors WHERE name LIKE '%s%')) ", (search_value,))
    elif search_type == SearchType.PUBLISHER:
        cursor.execute("SELECT isbn FROM book WHERE isbn in (SELECT isbn FROM publishes WHERE contributor_id IN (SELECT contributor_id FROM contributors WHERE name LIKE '%s%')) ", (search_value,))
    elif search_type == SearchType.GENRE:
        cursor.execute('SELECT isbn FROM book WHERE isbn in (SELECT isbn FROM book_genres WHERE genreID in (SELECT genreID FROM genre WHERE name = %s)) ', (search_value,))
    elif search_type == SearchType.RELEASE_DATE:
        cursor.execute('SELECT isbn FROM book WHERE release_date = %s ', (search_value,))
    rows = cursor.fetchall()
    for row in rows:
        book = populate_book(row, cursor)
        if book:
            books.append(book)
  
    return books


