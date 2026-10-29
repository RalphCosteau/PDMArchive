import hashlib
import DB

def login(username, password):
    hashed_pass = hashlib.sha256(password.encode()).hexdigest()
    rows = DB.execute_query('SELECT username FROM "user" WHERE username = %s AND password = %s;', (username, hashed_pass), one=True)
    if rows:
        user = rows[0]
        return user
    return False