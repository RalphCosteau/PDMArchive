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

load_dotenv()

username = os.getenv("YOUR_CS_USERNAME")
password = os.getenv("YOUR_CS_PASSWORD")
dbName = "p320_22"
dbParams = {
                'dbname': dbName,
                'user': username,
                'password': password,
                'host': 'localhost',
                'port': -1 # gets changed properly when SSH tunnel opened
            }


# ==================================================================================================== #

# STATIC APPLICATION SETTINGS

# Determines whether or not to use subprocess instead of ANSI escape sequences to clear the application screen.
USE_SUBPROCESS = True

# NOTE turn this off for finished versions of the app
SHOW_CONNECTION_DEBUG = True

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
            connection = openConnection()
            user = UserAuth.login(username, password, connection.cursor())
            closeConnection(connection)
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
            connection = openConnection()
            user_taken = UserCreation.check_username_taken(username, connection.cursor())
            closeConnection(connection)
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
            connection = openConnection()
            create_user = UserCreation.new_user(user_info, connection.cursor())
            closeConnection(connection)
            if create_user:
                success = True
                session_id = secrets.token_urlsafe(16)
                current_username = username

# Main Menu (placeholder for now)
def main_menu():
    choice = -999 # placeholder
    while choice != ParseInput.pdm_cli_options.EXIT.value:
        clear_screen()
        print(f'Welcome {current_username}!')
        choice = get_integer_from_user(ParseInput.PDM_CLI_PROMPT, min_bound=min_enum_value(ParseInput.pdm_cli_options), max_bound=max_enum_value(ParseInput.pdm_cli_options))
        match choice:
            case ParseInput.pdm_cli_options.EXIT.value:
                break
            case ParseInput.pdm_cli_options.BOOKS.value:
                books_menu()
            case ParseInput.pdm_cli_options.COLLECTIONS.value:
                collections_menu()
            case ParseInput.pdm_cli_options.USERS.value:
                users_menu()
            case _:
                print(f"Unsupported choice {choice}!")
    # exits program

def books_menu():
    print("TODO")
    choice = -999
    while choice != ParseInput.books_cli_options.EXIT.value:
        clear_screen()
        print("Showing Books")
        choice = get_integer_from_user(ParseInput.COLLECTIONS_CLI_PROMPT, min_bound=min_enum_value(ParseInput.books_cli_options), max_bound=max_enum_value(ParseInput.books_cli_options))
        match choice:
            case ParseInput.books_cli_options.EXIT.value:
                break
            case ParseInput.books_cli_options.SEARCH.value:
                print("TODO")
            case ParseInput.books_cli_options.VIEW.value:
                print("TODO")
            case ParseInput.books_cli_options.RATE.value:
                print("TODO")
            case _:
                print(f"Unsupported choice {choice}!")
    # returns to main menu

def collections_menu():
    choice = -999
    while choice != ParseInput.collections_cli_options.EXIT.value:
        clear_screen()
        print("Showing Collections")
        choice = get_integer_from_user(ParseInput.BOOKS_CLI_PROMPT, min_bound=min_enum_value(ParseInput.collections_cli_options), max_bound=max_enum_value(ParseInput.collections_cli_options))
        match choice:
            case ParseInput.collections_cli_options.EXIT.value:
                break
            case ParseInput.collections_cli_options.CREATE.value:
                print("TODO")
            case ParseInput.collections_cli_options.LIST.value:
                print("TODO")
            case ParseInput.collections_cli_options.MODIFY.value:
                print("TODO")
            case ParseInput.collections_cli_options.VIEW.value:
                print("TODO")
            case ParseInput.collections_cli_options.DELETE.value:
                print("TODO")
            case _:
                print(f"Unsupported choice {choice}!")
    # returns to main menu
    
def users_menu():
    choice = -999
    while choice != ParseInput.books_cli_options.EXIT.value:
        clear_screen()
        print("Showing Users")
        choice = get_integer_from_user(ParseInput.USERS_CLI_PROMPT, min_bound=min_enum_value(ParseInput.users_cli_options), max_bound=max_enum_value(ParseInput.users_cli_options))
        match choice:
            case ParseInput.users_cli_options.EXIT.value:
                break
            case ParseInput.users_cli_options.SEARCH.value:
                print("TODO")
            case ParseInput.users_cli_options.VIEW_USER.value:
                print("TODO")
            case ParseInput.users_cli_options.FOLLOW.value:
                print("TODO")
            case ParseInput.users_cli_options.UNFOLLOW.value:
                print("TODO")
            case ParseInput.users_cli_options.VIEW_FOLLOWING.value:
                print("TODO")
            case ParseInput.users_cli_options.VIEW_FOLLOWERS.value:
                print("TODO")
            case _:
                print(f"Unsupported choice {choice}!")
    # returns to main menu


# ==================================================================================================== #
def open_ssh_tunnel():
    try:
        with SSHTunnelForwarder(('starbug.cs.rit.edu', 22),
                                ssh_username=username,
                                ssh_password=password,
                                remote_bind_address=('127.0.0.1', 5432)) as server:
            dbParams['port'] = server.local_bind_port
            server.start()
            if SHOW_CONNECTION_DEBUG: print("SSH tunnel established...")

            main()
    except Exception as e:
        print(e)
        if SHOW_CONNECTION_DEBUG: print("Connection failed!")

def execute_query(query, one) -> list:
    with openConnection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            if(one):
                row = cursor.fetchone()
                closeConnection(conn)
                return [row]
            rows = cursor.fetchall()
            closeConnection(conn)
            return rows


def openConnection() -> psycopg.Connection:
    if SHOW_CONNECTION_DEBUG: print("Connecting to database...")
    connection_attempt = psycopg.connect(**dbParams)
    if SHOW_CONNECTION_DEBUG: print("Database connection established...")
    return connection_attempt
def closeConnection(conn: psycopg.Connection):
    conn.close()
    if SHOW_CONNECTION_DEBUG: print("Database connection closed...")

if __name__ == "__main__":
    open_ssh_tunnel()