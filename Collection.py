import psycopg

id_count = 0
def next_id():
    global id_count
    id_count += 1
    return id_count

def create_collection(name, owner_username, books, db):
    new_id = next_id()

def add_book(book, collection):
    collection.books.add(book)

def remove_book(book, collection):
    collection.books.remove(book)

def delete_collection(collection):
    del collection.books
