from enum import Enum
import os
import subprocess
import datetime
from typing import Type
# Determines whether or not to use subprocess instead of ANSI escape sequences to clear the application screen.
USE_SUBPROCESS = True

def clear_screen():
    if USE_SUBPROCESS:
            if os.name == 'nt':
                subprocess.run('cls', shell=True) # Windows support
            else:
                subprocess.run(['clear']) # macOS and Linux support
    else:
        print("\033[H\033[J", end="") # ANSI escape sequence to clear screen

def tokenize_input(prompt: str = ": ") -> list[str]:
    input_string = input(prompt)
    return input_string.lower().split()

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

def get_date_from_user(prompt: str = ": "):
    error_message = '''Please enter a date in the given format 'YYYY-MM-DD':'''
    while True:
        value = input(prompt)
        if (len(value) != 10):
            print(error_message)
            continue
        try:
            datetime.datetime.strptime(value, '%y-%m-%d')
        except ValueError:
            print(error_message)
        return value

def get_time_from_user(prompt: str = ": "):
    error_message = '''Please enter a time in the following format 'HR:MN' or presse Enter for the time right now:'''
    while True:
        value = input(prompt)
        if(len(value) == 0):
            return datetime.datetime.now().strftime('%H:%M')
        if (len(value) != 5):
            print(error_message)
            continue
        try:
            value = datetime.datetime.strptime(value, '%H:%M')
        except ValueError:
            print(error_message)
        return value

def get_isbn_from_user(prompt: str = ": ") -> int | None:
    error_message = '''Please enter a valid numeric ISBN-10 corresponding to a book or bypass with enter:'''
    while True:
        value = input(prompt)
        if(len(value) == 0):
            return None
        if(len(value) == 10 and value.isnumeric()):
            return int(value)
        else:
            print(error_message)


def min_enum_value(enum_class: Type[Enum]):
    return min(item.value for item in enum_class)

def max_enum_value(enum_class: Type[Enum]):
    return max(item.value for item in enum_class)
