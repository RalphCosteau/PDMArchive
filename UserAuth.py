import datetime
import hashlib
import DB

def login(username, password):
    hashed_pass = hashlib.sha256((password+username).encode()).hexdigest()
    rows = DB.execute_query('SELECT username FROM "user" WHERE username = %s AND password = %s;', (username, hashed_pass), one=True)
    if rows:
        access_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        DB.execute_query('INSERT INTO "access_log" (username, access_time) VALUES (%s, %s)', (username, access_date))
        user = rows[0]
        return user
    return False
