"""
Contains the tools used in the library.
"""
import sys

if sys.version_info < (3, 10):
    from . import terminal
    __all__ = ["terminal"]
else:
    from . import youtube, terminal
    __all__ = ["youtube", "terminal"]


