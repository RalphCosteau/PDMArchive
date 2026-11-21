from enum import Enum
from typing import Optional
from BookData import Book
from BookData import Rating
import UserProfile
import datetime
import DB


class SearchType(Enum):
    TITLE = 0
    AUTHOR = 1
    PUBLISHER = 2
    GENRE = 3
    RELEASE_DATE = 4
    ISBN = 5


SEARCHQUERIES: list = [
    """SELECT b.isbn, b.release_date, b.audience, b.title, b.length FROM "book" b WHERE lower(b.title) LIKE '%%%s%%' """,
    """SELECT b.isbn, b.release_date, b.audience, b.title, b.length, c.name
            FROM "book" b INNER JOIN
                ("authors" a INNER JOIN "contributors" c ON a.contributor_id = c.contributor_id)
                ON b.isbn = a.isbn WHERE lower(c.name) LIKE '%%%s%%' """,
    """SELECT b.isbn, b.release_date, b.audience, b.title, b.length, c.name
                FROM "book" b INNER JOIN 
                    ("publishes" p INNER JOIN "contributors" c ON p.contributor_id = c.contributor_id)
                ON b.isbn = p.isbn WHERE lower(c.name)
                LIKE '%%%s%%' """,
    """SELECT b.isbn, b.release_date, b.audience, b.title, b.length, g.name
                FROM "book" b INNER JOIN
                    ("book_genre" bg INNER JOIN "genre" g ON bg.genre_id = g.genre_id)
                ON b.isbn = bg.isbn WHERE lower(g.name)
                LIKE '%%%s%%' """,
    """SELECT b.isbn, b.release_date, b.audience, b.title, b.length
                FROM "book" b
                WHERE b.release_date = '%%%s%%' """,
    """SELECT b.isbn, b.release_date, b.audience, b.title, b.length FROM book b WHERE b.isbn = %s """,
]

# Creates a list of recommended books based on
RECOMMENDATION: str = """
    WITH book_list AS (SELECT r.isbn from reading_session r where r.username = '%s'),
other_user_recs AS
    (
        SELECT r.isbn AS recommendation_isbn, COUNT(*) AS count
        from reading_session r
        WHERE r.username in
              (
                  SELECT r.username
                  FROM reading_session r
                  where r.isbn in (SELECT isbn from book_list)
                    and r.username != '%s'
                  GROUP BY r.username
                  ORDER BY COUNT(DISTINCT r.isbn) DESC
                  limit 20)
          AND r.isbn not in (SELECT isbn from book_list)
        GROUP BY r.isbn
        order by count DESC
    ),
author_list AS
    (
        SELECT a.contributor_id, a.isbn from authors a
        where a.contributor_id in (
            SELECT a.contributor_id from authors a
            WHERE a.isbn in (SELECT isbn from book_list))
    )
SELECT recommendation_isbn from other_user_recs
ORDER BY (recommendation_isbn IN (SELECT isbn from author_list))::int::float*%s + count DESC
limit %s
    """


class SortTypes(Enum):
    GENERIC = 0
    TITLE = 1
    RELEASE_DATE = 2
    GENRE = 3
    PUBLISHER = 4


SORTQUERIES = [
    """ORDER BY b.title ASC, b.release_date""",
    """ORDER BY b.title""",
    """ORDER BY b.release_date""",
]


# NOTE - I needed to get the top 10 books elsewhere so I made a generalized method
def get_top_20_books_last_90_days():
    return get_top_n_books_last_90_days("20")


def get_top_n_books_last_90_days(n: str):
    query = """SELECT r.isbn FROM ratings r
WHERE r.isbn IN
(SELECT b.isbn
 FROM book b
 WHERE b.release_date >= NOW() - INTERVAL '90' day)
GROUP BY r.isbn
ORDER BY AVG(r.stars) DESC
LIMIT %s""" % (n)
    rows = DB.execute_query(query)
    books = []
    for isbn in rows:
        book = populate_book(isbn[0], None)
        books.append(book)
    return books


def get_top_20_books_following(username):
    rows = DB.execute_query(
        """SELECT r.isbn
        FROM "follows" f INNER JOIN "ratings" r ON f.following_username = r.username
        WHERE f.follower_username = %s
        GROUP BY r.isbn
        ORDER BY AVG(r.stars) DESC
        LIMIT 20""",
        (username,),
    )
    books = []
    for isbn in rows:
        book = populate_book(isbn[0], None)
        books.append(book)
    return books


def get_top_5_books_month():
    rows = DB.execute_query("""SELECT r.isbn FROM ratings r
    WHERE r.isbn IN
    (SELECT b.isbn
    FROM book b
    WHERE extract(MONTH FROM b.release_date) = extract(MONTH FROM CURRENT_DATE) AND extract(YEAR FROM b.release_date) = extract(YEAR FROM CURRENT_DATE))
    GROUP BY r.isbn
    ORDER BY AVG(r.stars) DESC
    LIMIT 5""")
    books = []
    for isbn in rows:
        book = populate_book(isbn[0], None)
        books.append(book)
    return books


def get_top_10_recommended_books(username: str):
    # The 2.5 is the boost to score that books get if their author has been read by this user
    # The 10 is the number of books to recommend
    query: str = RECOMMENDATION % (username, username, "2.5", "10")
    rows = DB.execute_query(query)
    type_of_rec: int = 0

    # Backup recommendation 1 (in case the user hasn't read a book that another user has read)
    if len(rows) == 0:
        type_of_rec = 1
        backup_query = """
        WITH book_list AS (SELECT r.isbn from reading_session r where r.username = '%s')
        SELECT a.isbn from authors a
        where a.contributor_id in (
            SELECT a.contributor_id from authors a
            WHERE a.isbn in (SELECT isbn from book_list))
        AND a.isbn not in (SELECT isbn from book_list)
        LIMIT 10
        """
        backup_query = backup_query % (username)
        rows = DB.execute_query(backup_query)

    books = []
    # Backup recommendation 2 (in case the user hasn't read anything)
    if len(rows) == 0:
        type_of_rec = 2
        books = get_top_n_books_last_90_days("10")
    else:
        books = []
        for isbn in rows:
            book = populate_book(isbn[0], None)
            books.append(book)
    return books, type_of_rec


def search_user(email):
    rows = DB.execute_query(
        'SELECT username, email FROM "user" WHERE email LIKE %s', (f"%{email}%",)
    )
    if rows:
        return rows
    else:
        return None


def get_users_following_this_user(username):
    rows = DB.execute_query(
        'SELECT u.username, u.email FROM "user" u JOIN "follows" f ON u.username = f.follower_username WHERE f.following_username = %s',
        (username,),
    )
    if rows:
        return rows
    else:
        return None


def get_users_this_user_follows(username):
    rows = DB.execute_query(
        'SELECT u.username, u.email FROM "user" u JOIN "follows" f ON u.username = f.following_username WHERE f.follower_username = %s',
        (username,),
    )
    if rows:
        return rows
    else:
        return None


def get_if_user_follows(follower, followee) -> bool:
    res = DB.execute_query(
        'SELECT 1 from "follows" WHERE follower_username = %s AND following_username = %s LIMIT 1',
        (follower, followee),
    )
    return bool(res)


def follow_user(follower, followee):
    res = DB.execute_query(
        'INSERT INTO "follows" (follower_username, following_username) VALUES (%s, %s) RETURNING follower_username',
        (follower, followee),
        one=True,
    )
    if res:
        return True
    else:
        return False


def unfollow_user(follower, followee):
    res = DB.execute_query(
        'DELETE FROM "follows" WHERE follower_username = %s AND following_username = %s RETURNING follower_username',
        (follower, followee),
        one=True,
    )
    if res:
        return True
    else:
        return False


def rate_book(isbn, username, stars):
    res = DB.execute_query(
        'INSERT INTO "ratings" (isbn, username, stars) VALUES (%s, %s, %s) RETURNING isbn',
        (isbn, username, stars),
        one=True,
    )
    if res:
        return True
    else:
        return False


def get_ratings(isbn):
    rows = DB.execute_query(
        "SELECT username, stars FROM ratings WHERE isbn = %s", (isbn,)
    )
    ratings = [Rating(user=row[0], stars=row[1]) for row in rows]
    return ratings


def get_if_isbn_exists(isbn):
    res = DB.execute_query('SELECT 1 FROM "book" WHERE isbn = %s LIMIT 1', (isbn))
    return bool(res)


def sort_books(books, sort_type: SortTypes, asc):
    if sort_type == SortTypes.GENERIC:
        books.sort(
            key=lambda x: (
                x.title,
                datetime.datetime.strptime(x.release_date, "%Y-%m-%d"),
            ),
            reverse=asc,
        )
    elif sort_type == SortTypes.TITLE:
        books.sort(key=lambda x: x.title, reverse=asc)
    elif sort_type == SortTypes.RELEASE_DATE:
        books.sort(key=lambda x: x.release_date.year, reverse=asc)
    elif sort_type == SortTypes.PUBLISHER:
        books.sort(key=lambda x: sorted(x.publisher, reverse=asc)[0], reverse=asc)
    elif sort_type == SortTypes.GENRE:
        books.sort(key=lambda x: sorted(x.genre, reverse=asc)[0], reverse=asc)
    return books


def populate_book(isbn, book: Book | None = None) -> Optional[Book]:
    if book == None:
        row = DB.execute_query(
            'SELECT b.isbn, b.release_date, b.audience, b.title, b.length FROM "book" b WHERE isbn = %s;',
            (isbn,),
            one=True,
        )
        if row is None:
            return None
        book = Book(isbn, row[4], row[3], row[2], row[1])

    book.genre = [
        row[0]
        for row in DB.execute_query(
            """SELECT g.name FROM "genre" g INNER JOIN "book_genre" bg ON g.genre_id = bg.genre_id WHERE bg.isbn = %s""",
            (isbn,),
        )
    ]
    book.author = [
        row[0]
        for row in DB.execute_query(
            """SELECT c.name FROM "contributors" c INNER JOIN "authors" a ON c.contributor_id = a.contributor_id WHERE a.isbn = %s""",
            (isbn,),
        )
    ]
    book.editor = [
        row[0]
        for row in DB.execute_query(
            """SELECT c.name FROM "contributors" c INNER JOIN "edits" e ON c.contributor_id = e.contributor_id WHERE e.isbn = %s""",
            (isbn,),
        )
    ]
    book.publisher = [
        row[0]
        for row in DB.execute_query(
            """SELECT c.name FROM "contributors" c INNER JOIN "publishes" p ON c.contributor_id = p.contributor_id WHERE p.isbn = %s""",
            (isbn,),
        )
    ]
    book.ratings = get_ratings(isbn)
    return book


def search_books(
    search_type: SearchType, search_value: str, sort_type: SortTypes, asc: bool
):
    books = []
    query = SEARCHQUERIES[search_type.value] % (search_value.lower())
    if sort_type.value < 3:
        query += SORTQUERIES[sort_type.value]
        if asc:
            query += " ASC;"
        else:
            query += " DESC;"

    rows = DB.execute_query(query)
    for row in rows:
        if search_type.value > 0 and search_type.value < 4:
            isbn, release_date, audience, title, length, query_value = row
        else:
            isbn, release_date, audience, title, length = row
        release_date = str(release_date)
        book = Book(
            isbn=isbn,
            length=length,
            title=title,
            audience=audience,
            release_date=datetime.datetime.strptime(release_date, "%Y-%m-%d"),
        )
        match search_type:
            case SearchType.AUTHOR:
                book.author = [query_value]  # type: ignore the lsp is throwing a fit about query_value being possibly unassigned when it can't be
            case SearchType.GENRE:
                book.genre = [query_value]  # type: ignore
            case SearchType.PUBLISHER:
                book.publisher = [query_value]  # type: ignore
            case _:
                pass
        if book:
            populate_book(book.isbn, book)
            books.append(book)
    if sort_type.value >= 3:
        sort_books(books, sort_type, asc)

    return books


def readBook(username, isbn, book, startTime, endTime, pgStart, pgEnd):
    distance = pgEnd - pgStart
    now = datetime.datetime.now()
    if pgEnd > book.length:
        pgEnd = book.length
        pgStart = pgEnd - distance
    res = DB.execute_query(
        'INSERT INTO "reading_session" (username, isbn, starttime, endtime, startpage, endpage) VALUES (%s, %s, %s, %s, %s, %s) RETURNING username',
        (
            username,
            isbn,
            now.replace(hour=startTime.hour, minute=startTime.minute),
            now.replace(hour=endTime.hour, minute=endTime.hour),
            pgStart,
            pgEnd,
        ),
        one=True,
    )
    if res:
        return True
    else:
        return False


def get_profile(target_user):
    num_collections = UserProfile.get_num_collections(target_user)
    num_followers = UserProfile.get_num_following(target_user)
    num_following = UserProfile.get_num_following(target_user)
    top_ten = UserProfile.get_user_top_ten(target_user)
    print(f"Collections: {num_collections}")
    print(f"Followers: {num_followers}")
    print(f"Following: {num_following}")
    print(f"{target_user}'s top ten:")
    for book in top_ten:
        print(book[0])
