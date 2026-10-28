import datetime
import psycopg
import os
import subprocess
import UserAuth
import UserCreation
import secrets
from sshtunnel import SSHTunnelForwarder
from dotenv import load_dotenv, dotenv_values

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

def main():
    login_screen()
    clear_screen()
    main_menu()

# Login and Account Creations

def login_screen():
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
            user = UserAuth.login(username, password)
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
            user_taken = UserCreation.check_username_taken(username)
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
            create_user = UserCreation.new_user(user_info)
            if create_user:
                success = True
                session_id = secrets.token_urlsafe(16)
                current_username = username

# Main Menu (placeholder for now)
def main_menu(db):
    print(f'Welcome {current_username}!')
    print('Press 1 to Exit.')
    choice = get_integer_from_user(min_bound=1, max_bound=1)

# ==========
# HELPER METHODS
# ==========
def clear_screen():
    if USE_SUBPROCESS:
            if os.name == 'nt':
                subprocess.run('cls', shell=True) # Windows support
            else:
                subprocess.run(['clear']) # macOS and Linux support
    else:
        print("\033[H\033[J", end="") # ANSI escape sequence to clear screen

def get_integer_from_user(prompt: str = ": ", min_bound: int | None = None, max_bound: int | None = None) -> int:
    error_message = f"Seeking number value" if min_bound is None and max_bound is None else f"Seeking value at least {min_bound}" if min_bound is not None and max_bound is None else f"Seeking value at most {max_bound}" if min_bound is None and max_bound is not None else f"Seeking value between {min_bound} and {max_bound}"
    while True:
        try:
            value = int(input(prompt))
            if (min_bound is not None and value < min_bound) or (max_bound is not None and value > max_bound):
                print(error_message)
                continue
            return value
        except ValueError:
            print(error_message)

def get_string_from_user(prompt: str = ": ", min_length: int | None = None, max_length: int | None = None):
    error_message = f"Seeking input" if min_length is None and max_length is None else f"Seeking input at least {min_length} characters long" if min_length is not None and max_length is None else f"Seeking input at most {max_length} characters long" if min_length is None and max_length is not None else f"Seeking input between {min_length} and {max_length} characters"
    while True:
        value = input(prompt)
        if (min_length is not None and len(value) < min_length) or (max_length is not None and len(value) > max_length):
            print(error_message)
            continue
        return value

# ==================================================================================================== #

try:
    with SSHTunnelForwarder(('starbug.cs.rit.edu', 22),
                            ssh_username=username,
                            ssh_password=password,
                            remote_bind_address=('127.0.0.1', 5432)) as server:
        params = {
            'dbname': dbName,
            'user': username,
            'password': password,
            'host': 'localhost',
            'port': server.local_bind_port
        }
        server.start()
        print("SSH tunnel established")

        main()
except Exception as e:
    print(e)
    print("Connection failed")

def execute_query(query, one) -> list:
   openConnection()

   with openConnection() as conn:
         with conn.cursor() as cursor:
              cursor.execute(query)
              if(one):
                  row = cursor.fetchone()
                  closeConnection()
                  return [row]
              rows = cursor.fetchall()
              closeConnection()
              return rows


def openConnection() -> psycopg.Connection:
   print("Database connection established")
   return psycopg.connect(**params)
def closeConnection(conn: psycopg.Connection):
   conn.close()
   print("Database connection closed")
   