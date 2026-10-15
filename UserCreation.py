import hashlib
import psycopg

def new_user(info, cursor):
    username, password, first_name, last_name, email, creation_date = info
    hash_pass = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute('INSERT INTO "user" (username, password, firstname, lastname, email, creationdate) VALUES (%s, %s, %s, %s, %s, %s);', (username, hash_pass, first_name, last_name, email, creation_date))
    cursor.connection.commit()
    if cursor.rowcount > 0:
        return True
    else:
        return False

def check_username_taken(try_username, cursor):
    cursor.execute('SELECT username FROM "user" WHERE username = %s;', (try_username, ))
    row = cursor.fetchone()
    if row:
        return True
    else:
        return False