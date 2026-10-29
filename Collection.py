import psycopg

id_count = -1

def next_id():
    global id_count
    id_count += 1
    return id_count

def create_collection(name, owner_username, isbns, cursor):
    new_id = next_id()
    cursor.execute('INSERT INTO "collection" (collection_id, owner_username, name) VALUES (%s, %s, %s);)', (new_id, owner_username, name))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        for isbn in isbns:
            cursor.execute('INSERT INTO "collection_books" (collection_id, isbn) VALUES (%s, %s);)', (new_id, isbn))
            cursor.connection.commit()
            if cursor.rowcount > 0:
                continue
            else:
                print(f'{isbn} was not added to collection {name}')
    else:
        print(f'Error creating collection {name}')
        return False
    return True

def add_isbn(isbn, collection_id, cursor):
    cursor.execute('INSERT INTO "collection_books" (collection_id, isbn) VALUES (%s, %s);)', (collection_id, isbn))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        print(f'{isbn} was added to collection')
        return True
    else:
        print(f'{isbn} was not added to collection')
        return False

def remove_isbn(isbn, collection_id, cursor):
    cursor.execute('DELETE FROM "collection_books" WHERE "collection_id" = %s AND "isbn" = %s;', (collection_id, isbn))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        print(f'{isbn} was removed from collection')
        return True
    else:
        print(f'{isbn} does not exist in collection or was not removed')
        return False