from enum import Enum
from operator import ge

from BookData import Book;
import UserQuery;
from PostgresSSH import get_integer_from_user

class pdm_cli_options(Enum):
    EXIT = 0
    BOOKS = 1
    COLLECTIONS = 2
    USERS = 3

class books_cli_options(Enum):
    EXIT = 0
    SEARCH = 1
    VIEW = 2
    RATE = 3
    READ = 4

class collections_cli_options(Enum):
    EXIT = 0
    CREATE = 1
    LIST = 2
    MODIFY = 3
    VIEW = 4
    DELETE = 5

class users_cli_options(Enum):
    EXIT = 0
    SEARCH = 1
    VIEW_USER = 2
    FOLLOW = 3
    UNFOLLOW = 4
    VIEW_FOLLOWING = 5
    VIEW_FOLLOWERS = 6

class search_cli_options(Enum):
    EXIT = 0
    SORT = 1
    QUERY = 2

class collections_modify_cli_options(Enum):
    EXIT = 0
    REMOVE_BOOK = 1
    ADD_BOOK = 2
    RENAME = 3

class view_user_cli_options(Enum):
    EXIT = 0
    VIEW_FOLLOWING = 1
    VIEW_FOLLOWERS = 2
    VIEW_COLLECTIONS = 3
    VIEW_RATINGS = 4

def pdm_cli():
    command = get_integer_from_user(min_bound=0, max_bound=3)
    match(command):
        case pdm_cli_options.BOOKS.value:
            books_cli()
        case pdm_cli_options.COLLECTIONS.value:
            collections_cli()
        case pdm_cli_options.COLLECTIONS.value:
            collections_cli()
        case pdm_cli_options.EXIT.value:
            print("exiting");
            return;
        case _:
            print("command not recognized")


def books_cli():
    pass

def collections_cli():
    pass

def user_cli():
    pass

def book_search_cli():
    pass

def user_search_cli():
    pass

def collections_modify_cli():
    pass

def view_user_cli():
    pass
