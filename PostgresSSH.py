import DB
DB.init_db()
import datetime
import psycopg
import os
import ParseInput
import UserAuth
import UserCreation
import secrets
from sshtunnel import SSHTunnelForwarder
from dotenv import load_dotenv, dotenv_values
from Helpers import clear_screen, get_string_from_user, get_integer_from_user, min_enum_value, max_enum_value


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
    while True:
        clear_screen()
        login_screen()
        main_menu()
        if get_integer_from_user("Logged out. Quit application?\n\n1: Yes, quit\n2: Not yet, return to login\n: ", min_bound=1, max_bound= 2) == 1: return

# Login and Account Creations

def login_screen():
    clear_screen()
    
    print("You are not currently logged in.\n")
    print("1: Log In\n2: Create Account")
    choice = get_integer_from_user(min_bound=1, max_bound=2)
    
    if choice == 1:
        clear_screen()
        print("Logging In\n")
        
        success = False
        while not success:
            username = get_string_from_user("Enter username: ")
            password = get_string_from_user("Enter password: ")
            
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

            # Account creation
            create_user = UserCreation.new_user(user_info)
            if create_user:
                success = True
                session_id = secrets.token_urlsafe(16)
                current_username = username

# Main Menu (placeholder for now)
def main_menu():
    ParseInput.pdm_cli(current_username)

# ==================================================================================================== #

if __name__ == "__main__":
    main()
