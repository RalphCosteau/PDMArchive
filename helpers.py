import os
import subprocess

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