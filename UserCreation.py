import hashlib
import DB

def new_user(info):
    username, password, first_name, last_name, email, creation_date = info
    hash_pass = hashlib.sha256((password + username).encode()).hexdigest()
    
    newuser = DB.execute_query('INSERT INTO "user" (username, password, firstname, lastname, email, creationdate) VALUES (%s, %s, %s, %s, %s, %s) RETURNING username;', (username, hash_pass, first_name, last_name, email, creation_date), one=True)
    
    if newuser:
        DB.execute_query('INSERT INTO "access_log" (username, access_time) VALUES (%s, %s)', (username, creation_date))
        return True
    else:
        return False

def check_username_taken(try_username):
    check = DB.execute_query('SELECT username FROM "user" WHERE username = %s;', (try_username, ), one=True)
    
    if check:
        return True
    else:
        return False
