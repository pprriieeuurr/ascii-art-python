"""
Module from https://gitlab.pprriieeuurr.fr/guill_prieur/ascii-art-python-2
"""
__version__ = "2.2.0"
from .ascii_base import Image, Video

if __name__ == "__main__":
    print(Image.from_string("ASCII Art", 15))
