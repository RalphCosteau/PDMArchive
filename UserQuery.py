from enum import Enum
from typing import Optional
from BookData import Book
from BookData import Rating
import datetime

class SearchType(Enum):
    TITLE = 0
    AUTHOR = 1
    PUBLISHER = 2
    GENRE = 3
    RELEASE_DATE = 4

SEARCHQUERIES: list = [
        '''SELECT b.isbn, b.release_date, b.audience, b.title, b.length FROM "book" b WHERE b.title LIKE '%s%' ''',

        '''SELECT b.isbn, b.release_date, b.audience, b.title, b.length 
                FROM "book" b INNER JOIN
                    ("authors" a INNER JOIN "contributors" c ON a.contributor_id = c.contributor_id)
                ON b.isbn = a.isbn WHERE lower(c.name)
                LIKE '%s%' ''',

        '''SELECT b.isbn, b.release_date, b.audience, b.title, b.length 
                FROM "book" b INNER JOIN 
                    ("publishes" p INNER JOIN "contributors" c ON p.contributor_id = c.contributor_id)
                ON b.isbn = p.isbn WHERE lower(c.name)
                LIKE '%s%' ''',

        '''SELECT b.isbn, b.release_date, b.audience, b.title, b.length 
                FROM "book" b INNER JOIN 
                    ("book_genre" bg INNER JOIN "genre" g ON bg.genre_id = g.genre_id)
                ON b.isbn = bg.isbn WHERE lower(g.name)
                LIKE '%s%' ''',

        '''SELECT b.isbn, b.release_date, b.audience, b.title, b.length 
                FROM "book" b
                WHERE b.release_date = '%s' ''',
        ]

class SortTypes(Enum):
    GENERIC = 0
    TITLE = 1
    RELEASE_DATE = 2
    GENRE = 3
    PUBLISHER = 4

SORTQUERIES = [
        '''ORDER BY b.title ASC, b.release_date''',
        '''ORDER BY b.title'''
        '''ORDER BY b.release_date'''
        ]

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
    ratings = [Rating(user=row[0], stars=row[1]) for row in rows]
    return ratings


def sort_books(books, sort_type : SortTypes, asc):
    if sort_type == SortTypes.GENERIC:
        books.sort(key=lambda x: (x.title, datetime.datetime.strptime(x.release_date, "%Y-%m-%d")), reverse=asc)
    elif sort_type == SortTypes.TITLE:
        books.sort(key=lambda x: x.title, reverse=asc)
    elif sort_type == SortTypes.RELEASE_DATE:
        books.sort(key=lambda x: (x.release_date.year), reverse=asc)
    elif sort_type == SortTypes.PUBLISHER:
        books.sort(key=lambda x: sorted(x.publisher, reverse=asc)[0], reverse=asc)
    elif sort_type == SortTypes.GENRE:
        books.sort(key=lambda x: sorted(x.genre, reverse=asc)[0], reverse=asc)
    return books


def populate_book(isbn, cursor, book : Book | None = None) -> Optional[Book]:
    if(book == None):
        cursor.execute('SELECT b.isbn, b.release_date, b.audience, b.title, b.length FROM "book" b WHERE isbn = %s;', (isbn,))
        row = cursor.fetchone()
        book = Book(isbn, row[4], row[3], row[2], row[1])
    cursor.execute('''SELECT g.name FROM "genre" g INNER JOIN "book_genre" bg ON g.genre_id = bg.genre_id WHERE bg.isbn = %s''', (isbn,))
    book.genre = cursor.fetchall()
    cursor.execute('''SELECT c.name FROM "contributors" c INNER JOIN "authors" a ON c.contributor_id = a.contributor_id WHERE a.isbn = %s''', (isbn,))
    book.author = cursor.fetchall()
    cursor.execute('''SELECT c.name FROM "contributors" c INNER JOIN "edits" e ON c.contributor_id = e.contributor_id WHERE e.isbn = %s''', (isbn,))
    book.editor = cursor.fetchall()
    cursor.execute('''SELECT c.name FROM "contributors" c INNER JOIN "publishes" p ON c.contributor_id = p.contributor_id WHERE p.isbn = %s''', (isbn,))
    book.publisher = cursor.fetchall()
    book.ratings = get_ratings(cursor, isbn)

def search_books(search_type: SearchType, search_value: str, sort_type: SortTypes, asc: bool, cursor):
    books = []
    query = SEARCHQUERIES[search_type.value]%(search_value)
    if(sort_type.value < 3):
        query += SORTQUERIES[sort_type.value]
    if(asc):
        query += " ASC"
    else:
        query += " DESC"
    cursor.execute(query)
    rows = cursor.fetchall()
    for row in rows:
        isbn, release_date, audience, title, length = row;
        book = Book(isbn, release_date, audience, title, length)
        book = populate_book(isbn, cursor, book)
        if book:
            books.append(book)
    if(sort_type.value >= 3):
        sort_books(books, sort_type, asc)
  
    return books

def readBook(username, isbn, book, startTime, endTime, pgStart, pgEnd, cursor):
    distance = pgEnd - pgStart
    if pgEnd > book.length:
        pgEnd = book.length
        pgStart = pgEnd - distance
    cursor.execute('INSERT INTO "reading_session" (username, isbn, start_time, end_time, page_start, page_end) VALUES (%s, %s, %s, %s, %s, %s)', (username, isbn, startTime, endTime, pgStart, pgEnd))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        return True
    else:
        return False
