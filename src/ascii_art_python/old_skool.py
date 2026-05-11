"""
Old skool mode module for ASCII generation.

This module provides classes to process images and videos in old skool mode,
relying entirely on foreground edges for the ASCII representation.
"""

from typing import Optional, Any, List

from . import ascii_base

__all__ = ["Image", "Video"]


class Image(ascii_base.Image):
    """
    Image class for old skool mode ASCII representation.

    Inherits from ascii_base.Image and implements the conversion logic
    using only the edge characters.
    """

    def to_list(self, color_edges: bool = False, **kwargs: Any) -> List[str]:
        """
        Converts the image to a list of ASCII strings.

        Retrieves and returns only the edge characters representing 
        the image, ignoring backgrounds.

        Parameters
        -----------
        color_edges : bool
            If True, performs edge detection on LAB color channels to catch 
            isoluminant edges (better quality but slower). If False, uses 
            grayscale edge detection (faster, recommended for videos).

        Returns
        --------
        List[str]
            A list of strings where each string represents a row of the ASCII image.
        """
        return self.get_edges(color_edges = color_edges)


class Video(ascii_base.Video):
    """
    Video class for old skool mode ASCII representation.

    Inherits from ascii_base.Video and utilizes the old skool mode Image class
    to process video frames.
    """

    def __init__(
        self,
        path: str,
        width: Optional[int] = None,
        height: Optional[int] = None,
        fps: int = 10,
    ) -> None:
        """
        Initializes the Video instance for old skool mode processing.

        Parameters
        -----------
        path : str
            The file path to the input video.
        width : Optional[int]
            The desired width of the output video. If None, it is calculated automatically.
        height : Optional[int]
            The desired height of the output video. If None, it is calculated automatically.
        fps : int
            The frames per second to process the video at (default is 10).
        """
        super().__init__(path, Image, width, height, fps)
