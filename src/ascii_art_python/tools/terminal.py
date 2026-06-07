"""
Contains terminal-related functions used in the library
"""
import sys

__all__ = ["clean_print", "clear_terminal"]

def clean_print(s: str) -> None:
    """
    A function designed to replace Python's "print" function
    with the "print_in_terminal" function.

    Parameters
    ----------
    s : str
        The string to be printed.
    """
    sys.stdout.write("\033[H")
    sys.stdout.write(s)
    sys.stdout.flush()

def clear_terminal() -> None:
    """
    Allows you to erase the contents of the entire device,
    regardless of the operating system.
    """
    print("\033[H\033[2J", end="")
