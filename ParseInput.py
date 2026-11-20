import datetime
from enum import Enum
from operator import ge

import math
import random
from typing import Optional

from BookData import BOOK_ENTRY_HEADER, Book, Rating, display_rating, format_book_entry, view_book
import UserQuery
from Helpers import clear_screen, get_date_from_user, get_integer_from_user, get_isbn_from_user, get_string_from_user, get_time_from_user, min_enum_value, max_enum_value, tokenize_input
import Collection
import DB


BOOKS_CLI_PROMPT = '''
Choose an operation:
search: Search for a Book.
rate: Rate a Book.
read: Log a Reading Session.
recommend: Get recommended books
back: Go Back.
'''

class books_cli_options(Enum):
    EXIT = "back"
    SEARCH = "search"
    RATE = "rate"
    READ = "read"
    RECOMMEND = "recommend"

COLLECTIONS_CLI_PROMPT = '''
Choose an operation:
1: Create a Collection.
2: List your Collections.
3: Modify a Collection.
4: View a Collection.
5: Delete a Collection.
0: Go Back.
'''

class collections_cli_options(Enum):
    EXIT = "exit"
    CREATE = "create"
    LIST = "list"
    MODIFY = "modify"
    VIEW = "view"
    DELETE = "delete"

USERS_CLI_PROMPT = '''
Choose an operation:
1: Search for a User.
2: View a specific User.
3: Follow a specific User.
4: Unfollow a User
5: View Users you follow.
6: View Users following you.
0: Go Back.
'''

class users_cli_options(Enum):
    EXIT = "exit"
    SEARCH = "search"
    VIEW_USER = "user"
    FOLLOW = "follow"
    UNFOLLOW = "unfollow"
    VIEW_FOLLOWING = "following"
    VIEW_FOLLOWERS = "followers"

SEARCH_CLI_PROMPT = '''
Choose an operation:
1: View details of a Book
2: Change Sort
3: Change Query
0: Go Back
'''

SEARCH_FORCED_CLI_PROMPT = '''
Choose an operation:
1: View details of a Book
2: Change Sort
3: Change Query
0: Choose Book
'''

class search_cli_options(Enum):
    EXIT = "exit"
    VIEW = "view"
    SORT = "sort"
    QUERY = "query"

COLLECTIONS_MODIFY_CLI_PROMPT = '''
Choose an operation:
1: Remove a Book.
2: Add a Book.
3: Rename the collection.
0: Go Back.
'''

class collections_modify_cli_options(Enum):
    EXIT = "exit"
    REMOVE_BOOK = "remove"
    ADD_BOOK = "add"
    RENAME = "rename"


VIEW_USER_CLI_PROMPT = '''
Choose an operation:
1: View Users followed by the User.
2: View Users following the User.
3: View the User's Collections.
4: View User's Ratings.
0: Go Back.
'''

class view_user_cli_options(Enum):
    EXIT = "exit"
    VIEW_FOLLOWING = "following"
    VIEW_FOLLOWERS = "followers"
    VIEW_COLLECTIONS = "collections"
    VIEW_RATINGS = "ratings"

PDM_CLI_PROMPT = '''
Choose a section to browse:
1: Books.
2: Collections.
3: Users.
4. Stats
0: Exit.
'''

class pdm_cli_options(Enum):
    EXIT = "exit"
    BOOKS = "books"
    COLLECTIONS = "collections"
    STATS = "stats"
    USERS = "users"



STATS_CLI_PROMPT = '''
Choose the top:
1: 20 of the last 90 days.
2: 20 of people you follow.
3: 5 of the Month.
0: Back.
'''

def pdm_cli(username):
    while True:
        tokens = tokenize_input(prompt=PDM_CLI_PROMPT)
        match(tokens[0]):
            case pdm_cli_options.BOOKS.value:
                books_cli(username, tokens[1:])
            case pdm_cli_options.COLLECTIONS.value:
                collections_cli(username,tokens[1:])
            case pdm_cli_options.USERS.value:
                user_cli(username,tokens[1:])
            case pdm_cli_options.STATS.value:
                stats_cli(username)
            case pdm_cli_options.EXIT.value:
                print("exiting")
                return
            case _:
                print("command not recognized")

def display_books(books: list[Book]):
    if len(books) == 0:
        print("No books found")
        return
    for i in range(len(books)):
        print(f"%05d: {format_book_entry(books[i])}\n"%(i+1))

def stats_cli(username):
    while True:
        choice = get_integer_from_user(STATS_CLI_PROMPT, min_bound=0, max_bound=3)
        match(choice):
            case 1:
                books = UserQuery.get_top_20_books_last_90_days()
                display_books(books)
            case 2:
                books = UserQuery.get_top_20_books_following(username)
                display_books(books)
            case 3:
                books = UserQuery.get_top_5_books_month()
                display_books(books)
            case 0:
                pdm_cli(username)
                return
            case _:
                print("command not recognized")


def books_cli(username, tokens: Optional[list[str]] = None):
    while True:
        if tokens and tokens[0] in [books_cli_options.SEARCH.value, books_cli_options.RATE.value, books_cli_options.READ.value, books_cli_options.EXIT.value]:
            command = tokens
        else:
            command = tokenize_input(prompt=BOOKS_CLI_PROMPT)
        match(command[0]):
            case books_cli_options.SEARCH.value:
                book_search_cli(command[1:])
            case books_cli_options.RATE.value:
                isbn = book_search_cli(forced=True, commands=command[1:]) # makes the user input a book
                book = UserQuery.populate_book(isbn)
                if(book == None):
                    print("invalid book")
                else:
                    print(format_book_entry(book))
                    stars = get_integer_from_user("Enter a rating from 1 to 5", min_bound=1, max_bound=5)
                    rating = Rating(username, stars)
                    UserQuery.rate_book(book.isbn, username, stars)
                    print(display_rating(rating))
            case books_cli_options.READ.value:
                prompt = '''
Choose an option:
    1: read a specific book.
    2: read a random book from a collection.
''' 
                command = command[1:]
                if len(command) == 0 or not command[0] in ["specific", "random"]:
                    command = tokenize_input(prompt=BOOKS_CLI_PROMPT)
                match(command[0]):
                    case "specific":
                        isbn = book_search_cli(forced=True)
                        book = UserQuery.populate_book(isbn)
                        if(book == None):
                            print("invalid book")
                            continue
                        print(view_book(book))
                        start_time = get_time_from_user("Enter the start time of the reading session in 'HR:MN' format:")
                        end_time = get_time_from_user("Enter the end time of the reading session in 'HR:MN' format:")
                        start_page = get_integer_from_user("Enter the starting page of the reading session", min_bound=1, max_bound=book.length)
                        end_page = get_integer_from_user("Enter the ending page of the reading session", min_bound=start_page, max_bound=book.length)
                        UserQuery.readBook(username, isbn, book, start_time, end_time, start_page, end_page)
                    case "random":
                        name = get_string_from_user("Enter the collection name you want to read from: ")
                        collection_id = Collection.get_collection_id_from_name(username, name)
                        random_isbn = Collection.read_from_collection(collection_id)
                        if random_isbn is None:
                            print("Collection is empty or invalid")
                        else:
                            book = UserQuery.populate_book(random_isbn)
                            print(view_book(book))
                            start_time = get_time_from_user("Enter the start time of the reading session in 'HR:MN' format:")
                            end_time = get_time_from_user("Enter the end time of the reading session in 'HR:MN' format:")
                            start_page = get_integer_from_user("Enter the starting page of the reading session", min_bound=1, max_bound=book.length)
                            end_page = get_integer_from_user("Enter the ending page of the reading session", min_bound=start_page, max_bound=book.length)
                            UserQuery.readBook(username, random_isbn, book, start_time, end_time, start_page, end_page)
                        break
                    case _:
                        print("invalid command")
                break
            case books_cli_options.RECOMMEND.value:
                recommended_books, type_of_rec = UserQuery.get_top_10_recommended_books( username )
                if (type_of_rec == 0):
                    print("These book recommendations are based on what similar readers also read, biased towards authors you've read.")
                if (type_of_rec == 1):
                    print("No other readers are similar to you, so this recommendation is books from authors that you've read.")
                if (type_of_rec == 2):
                    print("You haven't read any books yet, so here's the recent top 10.")
                print(BOOK_ENTRY_HEADER + '\n')
                for i in range(len(recommended_books)):
                    print(f"%05d: {format_book_entry(recommended_books[i])}\n" % (i + 1))
                break
            case books_cli_options.EXIT.value:
                print("exiting")
                return
            case _:
                print("command not recognized")

def collections_cli(username, tokens: Optional[list[str]] = None):
    while True:
        if tokens and tokens[0] in [collections_cli_options.CREATE.value, collections_cli_options.LIST.value, collections_cli_options.MODIFY.value, collections_cli_options.VIEW.value, collections_cli_options.DELETE.value, collections_cli_options.EXIT.value]:
            command = tokens
        else:
            command = tokenize_input(prompt=COLLECTIONS_CLI_PROMPT)
        match command[0]:
            case collections_cli_options.CREATE.value:
                name = get_string_from_user("Enter the collection name: ")
                isbns = []
                while True:
                    isbn = book_search_cli(forced = True)
                    continu = tokenize_input("Add another book?\n0: No\n1: Yes")
                    isbns.append(isbn)
                    if continu[0] == "0" or continu[0] == "no":
                        break
                Collection.create_collection(name, username, tuple(isbns))

            case collections_cli_options.DELETE.value:
                if command[1:]:
                    name = command[1]
                else:
                    name = get_string_from_user("Enter the collection name you want to delete: ")
                del_id = Collection.get_collection_id_from_name(username, name)
                Collection.delete_collection(del_id)

            case collections_cli_options.LIST.value:
                Collection.list_collections(username)

            case collections_cli_options.MODIFY.value:
                if command[1:]:
                    collection_name = command[1]
                else:
                    collection_name = get_string_from_user("Enter the collection name: ")
                collection_id = Collection.get_collection_id_from_name(username, collection_name)
                collections_modify_cli(collection_id, command[2:])

            case collections_cli_options.VIEW.value:
                if command[1:]:
                    collection_name = command[1]
                else:
                    collection_name = get_string_from_user("Enter the collection name: ")
                collection_id = Collection.get_collection_id_from_name(username, collection_name)
                Collection.view_collection(collection_id)

            case collections_cli_options.EXIT.value:
                return

def user_cli(username, tokens: Optional[list[str]] = None):
    while True:
        if tokens and tokens[0] in [users_cli_options.SEARCH.value, users_cli_options.VIEW_USER.value, users_cli_options.FOLLOW.value, users_cli_options.UNFOLLOW.value, users_cli_options.VIEW_FOLLOWING.value, users_cli_options.VIEW_FOLLOWERS.value, users_cli_options.EXIT.value]:
            command = tokens
        else:
            command = tokenize_input(prompt=USERS_CLI_PROMPT)
        match command[0]:
            case users_cli_options.SEARCH.value:
                user_search_cli(username, command[1:])
            case users_cli_options.VIEW_USER.value:
                view_user_cli(username)
            case users_cli_options.FOLLOW.value:
                if command[1:]:
                    target = command[1]
                else:
                    target = get_string_from_user("Enter the username of who you want to follow: ")
                does_target_exist = DB.execute_query('SELECT 1 FROM "user" WHERE username = %s LIMIT 1', (target,), one=True)
                if not does_target_exist:
                    print("That user doesn't exist!")
                    continue
                is_already_following = UserQuery.get_if_user_follows(username, target)
                if not is_already_following:
                    UserQuery.follow_user(username, target)
                    print(f"Followed {target}")
            case users_cli_options.UNFOLLOW.value:
                if command[1:]:
                    target = command[1]
                else:
                    target = get_string_from_user("Enter the username of who you want to unfollow: ")
                is_already_following = UserQuery.get_if_user_follows(username, target)
                if is_already_following:
                    UserQuery.unfollow_user(username, target)
                    print(f"Unfollowed {target}")
                else:
                    print("You are not following that user!")
            case users_cli_options.VIEW_FOLLOWING.value:
                display_user_list(username, UserQuery.get_users_this_user_follows(username))
            case users_cli_options.VIEW_FOLLOWERS.value:
                display_user_list(username, UserQuery.get_users_following_this_user(username))
            case users_cli_options.EXIT.value:
                print("exiting")
                return
            case _:
                print("command not recognized")

def book_search_cli(forced = False, tokens: Optional[list[str]] = None) -> Optional[int]:
    prompt = '''
Search by:
0: Title
1: Author
2: Publisher
3: Genre
4: Release Date
5: ISBN
    '''
    sort_type_prompt = '''
Choose a Sort Type:
0: Generic title Asc and release date Asc/Desc
1: Title Asc/Desc
2: Release Date Asc/Desc
3: Genre Asc/Desc
4: Publisher Asc/Desc
    '''
    while True:
        query_type = get_integer_from_user(prompt=prompt, min_bound=0, max_bound=5)

        query = ""

        match (query_type):
            case UserQuery.SearchType.TITLE.value:
                query = get_string_from_user(prompt="Search for title: ", min_length=3, max_length=256)
            case UserQuery.SearchType.AUTHOR.value:
                query = get_string_from_user(prompt="Search for Author: ", min_length=3, max_length=256)
            case UserQuery.SearchType.PUBLISHER.value:
                query = get_string_from_user(prompt="Search for Publisher: ", min_length=3, max_length=256)
            case UserQuery.SearchType.GENRE.value:
                query = get_string_from_user(prompt="Search for Genre: ", min_length=3, max_length=256)
            case UserQuery.SearchType.RELEASE_DATE.value:
                while True:
                    query = get_date_from_user("Enter a date of the format 'YYYY-MM-DD'")
            case UserQuery.SearchType.ISBN.value:
                while True:
                    query = get_string_from_user(prompt="Enter ISBN: ", min_length=1, max_length=10)
                    if query.isdigit():
                        break
                    else:
                        print("Must be a number")

        sort_type = UserQuery.SortTypes.GENERIC

        Asc = True

        requery = True
        resort = False
        books: list[Book] = []

        while True:
            if requery:
                books: list[Book] = UserQuery.search_books(UserQuery.SearchType(query_type), query, sort_type, Asc)
                requery = False
            if resort:
                UserQuery.sort_books(books, sort_type, Asc)
                resort = False
            print(BOOK_ENTRY_HEADER + '\n')
            for i in range(len(books)):
                print(f"%05d: {format_book_entry(books[i])}\n"%(i+1))
            if(forced):
                command = get_string_from_user(prompt=SEARCH_FORCED_CLI_PROMPT)
            else:
                command = get_string_from_user(prompt=SEARCH_CLI_PROMPT)
            match (command):
                case search_cli_options.VIEW.value:
                    command = get_integer_from_user(prompt="Enter a selection number from the list of books:", min_bound=1,
                                                    max_bound=len(books))
                    book = UserQuery.populate_book(books[command -1].isbn, books[command - 1])
                    if(book == None):
                        print("Invalid book")
                        continue
                    print(view_book(book))
                    get_string_from_user(prompt="Enter anything to go back to search: ")
                case search_cli_options.SORT.value:
                    sort_type = UserQuery.SortTypes(get_integer_from_user(sort_type_prompt, min_bound=0, max_bound=4))
                    asc = not get_integer_from_user(prompt="0:Asc or 1:Desc| choose one:", min_bound=0, max_bound=1)
                    resort = True
                case search_cli_options.QUERY.value:
                    print("requerying...")
                    break
                case search_cli_options.EXIT.value:
                    if(forced):
                        if len(books) == 0:
                            print("There are no books under the current search to pick from")
                        elif len(books) == 1:
                            print(f"You chose {books[0]}")
                            return books[0].isbn
                        else:
                            command = get_integer_from_user(prompt="Enter a selection number from the list of books:", min_bound=1,
                                                            max_bound=len(books))
                            return books[command - 1].isbn
                    else:
                        print("exiting")
                        return None
                case _:
                    print("command not recognized")

    return 0

def user_search_cli(username, tokens: Optional[list[str]] = None):
    while True:
        if tokens and tokens[0]:
            email = tokens[0]
        else:
            email = get_string_from_user(prompt="Search by email: ")
        user_rows = UserQuery.search_user(email)
        if not user_rows:
            print(f"Couldn't find any user with similar email to '{email}'!")
            continue
        print(f"Found {len(user_rows)} possible matches!")
        display_user_list(username, user_rows)
        search_again = get_integer_from_user("Make another search?\n1: Yes\n0: No\n:", min_bound=0, max_bound=1)
        if search_again == 0:
            return

def collections_modify_cli(collection_id, tokens: Optional[list[str]] = None):
    while True:
        Collection.view_collection(collection_id)
        if tokens and tokens[0] in [collections_modify_cli_options.ADD_BOOK.value, collections_modify_cli_options.REMOVE_BOOK.value, collections_modify_cli_options.RENAME.value, collections_modify_cli_options.EXIT.value]:
            command = tokens
        else:
            command = tokenize_input(prompt=COLLECTIONS_MODIFY_CLI_PROMPT, min_bound=min_enum_value(collections_modify_cli_options), max_bound=max_enum_value(collections_modify_cli_options))
        match command[0]:
            case collections_modify_cli_options.ADD_BOOK.value:
                isbn = book_search_cli(forced=True)
                Collection.add_isbn(isbn, collection_id)

            case collections_modify_cli_options.REMOVE_BOOK.value:
                isbn = get_isbn_from_user(prompt="Enter the ISBN you want to remove: ")
                Collection.remove_isbn(isbn, collection_id)

            case collections_modify_cli_options.RENAME.value:
                name = get_string_from_user(prompt="Enter a new name: ")
                Collection.change_collection_name(collection_id, name)

            case collections_modify_cli_options.EXIT.value:
                return

def view_user_cli(username, tokens: Optional[list[str]] = None):
    if tokens and tokens[0]:
        user_look = tokens[0]
    else:    
        user_look = get_string_from_user("Enter the username of the user you want to look for: ")
    user_check = DB.execute_query('SELECT 1 FROM "user" WHERE username = %s LIMIT 1', (user_look,), one=True)
    if user_check:
        view_specific_user_cli(username, user_look)
        return
    else:
        print("Couldn't find a user with that username!")
    while True:
        user_look = get_string_from_user("Enter the username of the user you want to look for: ")
        user_check = DB.execute_query('SELECT 1 FROM "user" WHERE username = %s LIMIT 1', (user_look,), one=True)
        if user_check:
            view_specific_user_cli(username, user_look)
            return
        else:
            print("Couldn't find a user with that username!")

def display_user_list(viewer_username, user_rows): # user_rows assumes username, email but also checks for empty list or None
    if not user_rows:
        get_string_from_user("No users found, press Enter to leave this view\n: ")
        return
    print("View a user by typing in their number.")
    for index, user_row in enumerate(user_rows, start=1):
        print(f"{index}: Username: {user_row[0]}\t Email: {user_row[1]}")
    should_exit = get_integer_from_user("0: Exit This View\n: ", min_bound=0, max_bound=len(user_rows))
    if should_exit == 0:
        return None
    view_specific_user_cli(viewer_username, user_rows[should_exit - 1][0])
    return

def view_specific_user_cli(requester_username, target_username):
    while True:
        print(f"Viewing {target_username}\n")
        
        already_following = UserQuery.get_if_user_follows(requester_username, target_username)
        print("You are following this user!\n" if already_following else "You are not following this user yet.\n")
        cli_prompt = f'1: {"Stop Following User (Unfollow)" if already_following else "Start Following User (Follow)"}\n2: View Profile\n0: Go Back\n: '
        
        choice = get_integer_from_user(cli_prompt, min_bound=0, max_bound=2)
        match choice:
            case 0:
                return
            case 1:
                if already_following:
                    UserQuery.unfollow_user(requester_username, target_username)
                    continue
                UserQuery.follow_user(requester_username, target_username)
                continue
            case 2:
                UserQuery.get_profile(target_username)
                continue
