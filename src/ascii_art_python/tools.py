import sys

__all__ = ["clean_print", "clear_terminal"]

def clean_print(s: str) -> None:
    sys.stdout.write("\033[H")
    sys.stdout.write(s)
    sys.stdout.flush()

def clear_terminal() -> None:
    print("\033[H\033[2J", end="")