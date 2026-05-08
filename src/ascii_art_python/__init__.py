"""
Module from https://gitlab.pprriieeuurr.fr/guill_prieur/ascii-art-python-2
"""
__version__ = "2.0.2"
from . import new_skool
from . import old_skool
from . import full_mode

if __name__ == "__main__":
    print(new_skool.Image.from_string("ASCII Art", 15))
