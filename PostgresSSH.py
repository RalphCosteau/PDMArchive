import psycopg
import os
import subprocess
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

def main(db):
    login_screen()
    clear_screen()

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
            success = True
    else:
        clear_screen()
        print("Creating Account\n")
        
        success = False
        while not success:
            username = get_string_from_user("Choose username: ")
            password = get_string_from_user("Choose password: ")
            confirm = get_string_from_user("Confirm password: ")
            
            if (password != confirm):
                print("Passwords do not match!\n")
                continue
            
            # TODO attempt account creation
            success = True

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
    # TODO min_length and max_length check
    value = input(prompt)
    return value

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
except:
    print("Connection failed")