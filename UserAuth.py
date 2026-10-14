import psycopg
import hashlib

def login(username, password, cursor):
    hashed_pass = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute('SELECT username FROM "user" WHERE username = %s AND password = %s;', (username, hashed_pass))
    row = cursor.fetchone()
    if row:
        user = row[0]
        return user
    return False