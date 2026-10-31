import DB
import random

def init_id_count():
    row = DB.execute_query('SELECT COUNT(*) FROM "collection";', one=True)
    if row:
        return row[0] - 1
    else:
        return -1

id_count = init_id_count()

def next_id():
    global id_count
    id_count += 1
    return id_count

def create_collection(name, owner_username, isbns):
    new_id = next_id()
    DB.execute_query('INSERT INTO "collection" (collection_id, owner_username, name) VALUES (%s, %s, %s);', (new_id, owner_username, name))
    for isbn in isbns:
        DB.execute_query('INSERT INTO "collection_books" (collection_id, isbn) VALUES (%s, %s);', (new_id, isbn))
    print(f"Collection {name} created")

def get_collection_id_from_name(owner_username, name):
    row = DB.execute_query('SELECT "collection_id" FROM "collection" WHERE "owner_username" = %s AND "name" = %s;', (owner_username, name), one=True)
    if row:
        return row[0]
    else:
        return None
def add_isbn(isbn, collection_id):
    DB.execute_query('INSERT INTO "collection_books" (collection_id, isbn) VALUES (%s, %s);', (collection_id, isbn))

def remove_isbn(isbn, collection_id):
    DB.execute_query('DELETE FROM "collection_books" WHERE "collection_id" = %s AND "isbn" = %s;', (collection_id, isbn))

def delete_collection(collection_id):
    DB.execute_query('DELETE FROM "collection_books" WHERE "collection_id" = %s;', (collection_id, ))
    DB.execute_query('DELETE FROM "collection" WHERE "collection_id" = %s;', (collection_id, ))
    print("Collection deleted")

def change_collection_name(collection_id, name):
    DB.execute_query('UPDATE "collection" SET name = %s WHERE "collection_id" = %s;', (name, collection_id, ))

def get_books_from_collection_id(collection_id):
    return [row[0] for row in DB.execute_query('SELECT c.isbn from "collection_books" c where c.collection_id = %s;', (collection_id))]

def list_collections(owner_username):
    collections = DB.execute_query('SELECT * FROM "collection" WHERE "owner_username" = %s ORDER BY "name" ASC;', (owner_username, ))
    for collection in collections:
        collection_id = collection[0]
        collection_name = collection[2]
        collection_stats = DB.execute_query('SELECT COUNT(b.isbn) AS "numBooks", SUM(b.length) AS "totalPages" FROM "collection_books" c INNER JOIN "book" b ON c.isbn = b.isbn WHERE c.collection_id = %s;', (collection_id, ))
        if collection_stats[0] == 0:
            print(f"Collection {collection_name}, total books: {collection_stats[0]}")
        else:
            print(f"{collection_name}: {collection_stats[0][0]} book(s), {collection_stats[0][1]} total pages")

def view_collection(collection_id):
    books_in_collection = DB.execute_query('SELECT "b.isbn","title" FROM "collection_books" c INNER JOIN "book" b ON c.isbn = b.isbn WHERE c.collection_id = %s ORDER BY "title" ASC;', (collection_id, ))
    for book in books_in_collection:
        print(f"{book[0]}: {book[1]}")

def read_from_collection(collection_id):
    books_in_collection = DB.execute_query('SELECT "isbn" FROM "collection_books" WHERE collection_id = %s;',(collection_id,))
    if books_in_collection:
        random_book = random.choice(books_in_collection)
        random_isbn = random_book[0]
        return random_isbn
    else:
        return None
