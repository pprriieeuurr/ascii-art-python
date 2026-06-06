import sys

__all__ = ["YOUTUBEDL_COMPATIBILITY", "SOUNDADD_COMPATIBILITY", "CURRENT_VERSION", "CompatibilityError"]

CURRENT_VERSION = sys.version_info
YOUTUBEDL_COMPATIBILITY = sys.version_info >= (3, 10)
SOUNDADD_COMPATIBILITY = sys.version_info >= (3, 9)

class CompatibilityError(Exception):
    """
    Raised when a feature is not compatible with the current Python version.
    """
    pass
