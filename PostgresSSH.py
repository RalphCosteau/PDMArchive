import datetime
import psycopg
import os
import subprocess
import UserAuth
import UserCreation
import secrets
from sshtunnel import SSHTunnelForwarder
from dotenv import load_dotenv, dotenv_values
from helpers import clear_screen, get_string_from_user, get_integer_from_user

load_dotenv()

username = os.getenv("YOUR_CS_USERNAME")
password = os.getenv("YOUR_CS_PASSWORD")
dbName = "p320_22"

# ==================================================================================================== #

# STATIC APPLICATION SETTINGS

# Determines whether or not to use subprocess instead of ANSI escape sequences to clear the application screen.
USE_SUBPROCESS = True

# ==================================================================================================== #

# ==========
# DYNAMIC APPLICATION VARIABLES
# ==========

current_username = None
session_id = None

# ==========
# APPLICATION SCREEN METHODS
# ==========

# Main UI Loop

def main(db):
    login_screen(db)
    clear_screen()
    main_menu(db)

# Login and Account Creations

def login_screen(db):
    clear_screen()
    
    print("You are not currently logged in.\n")
    print("1) Log In\n2) Create Account")
    choice = get_integer_from_user(min_bound=1, max_bound=2)
    
    if choice == 1:
        clear_screen()
        print("Logging In\n")
        
        success = False
        while not success:
            username = get_string_from_user("Enter username: ")
            password = get_string_from_user("Enter password: ")
            
            # TODO attempt login
            user = UserAuth.login(username, password, db)
            if user:
                success = True
                global session_id
                session_id = secrets.token_urlsafe(16)
                global current_username
                current_username = user
                print("Logged in as " + current_username)
            else:
                print("Invalid username or password.\n")
    else:
        clear_screen()
        print("Creating Account\n")
        
        success = False
        while not success:
            user_info = []

            username = get_string_from_user("Enter username: ")
            user_taken = UserCreation.check_username_taken(username, db)
            if user_taken:
                print("Username taken\n")
                continue

            user_info.append(username)

            password = get_string_from_user("Enter password: ")
            confirm = get_string_from_user("Confirm password: ")
            if (password != confirm):
                print("Passwords do not match!\n")
                continue
            else:
                user_info.append(password)

            first_name = get_string_from_user("Enter first name: ")
            user_info.append(first_name)

            last_name = get_string_from_user("Enter last name: ")
            user_info.append(last_name)

            email = get_string_from_user("Enter email: ")
            user_info.append(email)

            creation_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            user_info.append(creation_date)
            # TODO attempt account creation
            create_user = UserCreation.new_user(user_info, db)
            if create_user:
                success = True
                session_id = secrets.token_urlsafe(16)
                current_username = username

# Main Menu (placeholder for now)
def main_menu(db):
    print(f'Welcome {current_username}!')
    print('Press 1 to Exit.')
    choice = get_integer_from_user(min_bound=1, max_bound=1)

# ==================================================================================================== #

try:
    with SSHTunnelForwarder(('starbug.cs.rit.edu', 22),
                            ssh_username=username,
                            ssh_password=password,
                            remote_bind_address=('127.0.0.1', 5432)) as server:
        server.start()
        print("SSH tunnel established")
        params = {
            'dbname': dbName,
            'user': username,
            'password': password,
            'host': 'localhost',
            'port': server.local_bind_port
        }


        conn = psycopg.connect(**params)
        curs = conn.cursor()
        print("Database connection established")

        main(curs)

        conn.close()
except Exception as e:
    print(e)
    print("Connection failed")