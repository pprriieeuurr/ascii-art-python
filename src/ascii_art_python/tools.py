"""
TODO
"""
import sys

__all__ = ["clean_print", "clear_terminal"]

def clean_print(s: str) -> None:
    """
    TODO
    """
    sys.stdout.write("\033[H")
    sys.stdout.write(s)
    sys.stdout.flush()

def clear_terminal() -> None:
    """
    TODO
    """
    print("\033[H\033[2J", end="")
