import datetime
from enum import Enum
from operator import ge

from BookData import Book;
import UserQuery;
from PostgresSSH import get_integer_from_user, get_string_from_user

PDM_CLI_PROMPT = '''
Choose a section to browse:
0: Exit.
1: Books.
2: Collections.
3: Users.
'''

class pdm_cli_options(Enum):
    EXIT = 0
    BOOKS = 1
    COLLECTIONS = 2
    USERS = 3

BOOKS_CLI_PROMPT = '''
Choose an operation:
0: Go Back.
1: Search for a Book.
2: View details about a Book.
3: Rate a Book.
4: Log a Reading Session.
'''

class books_cli_options(Enum):
    EXIT = 0
    SEARCH = 1
    VIEW = 2
    RATE = 3
    READ = 4

COLLECTIONS_CLI_PROMPT = '''
Choose an operation:
0: Go Back.
1: Create a Collection.
2: List your Collections.
3: Modify a Collection.
4: View a Collection.
5: Delete a Collection.
'''

class collections_cli_options(Enum):
    EXIT = 0
    CREATE = 1
    LIST = 2
    MODIFY = 3
    VIEW = 4
    DELETE = 5

USERS_CLI_PROMPT = '''
Choose an operation:
0: Go Back.
1: Search for a User.
2: View a specific User.
3: Follow a specific User.
4: Unfollow a User
5: View Users you follow.
6: View Users following you.
'''

class users_cli_options(Enum):
    EXIT = 0
    SEARCH = 1
    VIEW_USER = 2
    FOLLOW = 3
    UNFOLLOW = 4
    VIEW_FOLLOWING = 5
    VIEW_FOLLOWERS = 6

SEARCH_CLI_PROMPT = '''
Choose an operation:
0: Go Back.
1: Change Sort.
2: Change Query.
'''

class search_cli_options(Enum):
    EXIT = 0
    SORT = 1
    QUERY = 2

COLLECTIONS_MODIFY_CLI_PROMPT = '''
Choose an operation:
0: Go Back.
1: Remove a Book.
2: Add a Book.
3: Rename the collection.
'''

class collections_modify_cli_options(Enum):
    EXIT = 0
    REMOVE_BOOK = 1
    ADD_BOOK = 2
    RENAME = 3

VIEW_USER_CLI_PROMPT = '''
Choose an operation:
0: Go Back.
1: View Users followed by the User.
2: View Users following the User.
3: View Users Ratings
'''

class view_user_cli_options(Enum):
    EXIT = 0
    VIEW_FOLLOWING = 1
    VIEW_FOLLOWERS = 2
    VIEW_COLLECTIONS = 3
    VIEW_RATINGS = 4


def get_date_from_user(prompt: str = ": "):
    error_message = '''
    Please enter a date in the given format 'YYYY-MM-DD' or press Enter for Today's Date:
    '''
    while True:
        value = input(prompt)
        if(len(value) == 0):
            return datetime.datetime.now().strftime('%y-%m-%d')
        if (len(value) != 10):
            print(error_message)
            continue
        try:
            datetime.datetime.strptime(value, '%y-%m-%d')
        except ValueError:
            print(error_message)
        return value

def get_time_from_user(prompt: str = ": "):
    error_message = '''
    Please enter a time in the following format 'HR:MT or presse Enter for the time right now:'
    '''
    while True:
        value = input(prompt)
        if(len(value) == 0):
            return datetime.datetime.now().strftime('%H:%M')
        if (len(value) != 10):
            print(error_message)
            continue
        try:
            datetime.datetime.strptime(value, '%H:%M')
        except ValueError:
            print(error_message)
        return value



def pdm_cli(cursor):
    while True:
        command = get_integer_from_user(prompt=PDM_CLI_PROMPT, min_bound=0, max_bound=3)
        match(command):
            case pdm_cli_options.BOOKS.value:
                books_cli(cursor)
            case pdm_cli_options.COLLECTIONS.value:
                collections_cli()
            case pdm_cli_options.COLLECTIONS.value:
                collections_cli()
            case pdm_cli_options.EXIT.value:
                print("exiting")
                return;
            case _:
                print("command not recognized")


def books_cli(cursor):
    while True:
        command = get_integer_from_user(prompt=BOOKS_CLI_PROMPT, min_bound=0, max_bound=4)
        match(command):
            case books_cli_options.SEARCH.value:
                book_search_cli(cursor)
            case books_cli_options.VIEW.value:
                break
            case books_cli_options.RATE.value:
                break
            case books_cli_options.READ.value:
                break
            case books_cli_options.EXIT.value:
                print("exiting")
                return;
            case _:
                print("command not recognized")

def collections_cli():
    pass

def user_cli():
    pass

def book_search_cli(cursor) -> int:
    prompt = '''
    Choose a Query Type:
    0: By Title.
    1: Author.
    2: Publisher.
    3: Genre
    4: Release Date.
    '''

    sort_type_prompt = '''
    Choose a Sort Type:
    0: Generic title Asc and release date Asc/Desc
    1: Title Asc/Desc
    2: Release Date Asc/Desc
    3: Genre Asc/Desc
    4: Publisher Asc/Desc
    '''
    query_type = get_integer_from_user(prompt=prompt, min_bound=0, max_bound=4)

    query = ""

    if(query_type != 4):
        query = get_string_from_user(prompt="Enter a name:", min_length=3, max_length=256)
    else:
        while True:
            query = get_string_from_user(prompt="Enter a date of the format 'YYYY-MM-DD'", min_length=10, max_length=10)
            try:
                datetime.datetime.strptime(query, '%Y-%m-%d')
                break
            except ValueError:
                continue
    
    sort_type = UserQuery.SortTypes.GENERIC

    Asc = True

    requery = True
    resort = False
    books : list[Book] = []
    
    while True:
        if requery:
            books : list[Book]= UserQuery.search_books(UserQuery.SearchType(query_type), query, sort_type, Asc, cursor)
            requery = False
        elif resort:
            UserQuery.sort_books(books, sort_type, Asc)
            resort = False
        for book in books:
            print(book)
        command = get_integer_from_user(prompt=SEARCH_CLI_PROMPT, min_bound=0, max_bound=2)
        match(command):
            case search_cli_options.SORT.value:
                sort_type = UserQuery.SortTypes(get_integer_from_user(sort_type_prompt, min_bound=0, max_bound=4))
                asc = not get_integer_from_user(prompt="0:Asc or 1:Desc| choose one:", min_bound=0, max_bound=1)
                break
            case search_cli_options.QUERY.value:
                query_type = get_integer_from_user(prompt=prompt, min_bound=0, max_bound=4)
                if(query_type != 4):
                    query = get_string_from_user(prompt="Enter a name:", min_length=3, max_length=256)
                else:
                    while True:
                        query = get_string_from_user(prompt="Enter a date of the format 'YYYY-MM-DD'", min_length=10, max_length=10)
                        try:
                            datetime.datetime.strptime(query, '%Y-%m-%d')
                            break
                        except ValueError:
                            continue
                requery = True
            case search_cli_options.EXIT.value:
                return books[0].isbn
    return 0

def user_search_cli():
    pass

def collections_modify_cli():
    pass

def view_user_cli():
    pass
