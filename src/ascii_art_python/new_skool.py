"""
New skool mode module for ASCII generation.

This module provides classes to process images and videos in new skool mode,
relying entirely on background characters for the ASCII representation.
"""

from typing import Union

from . import ascii_base

__all__ = ["Image", "Video"]


class Image(ascii_base.Image):
    """
    Image class for new skool mode ASCII representation.

    Inherits from ascii_base.Image and implements the conversion logic
    using only the background characters.
    """

    def to_list(self) -> list[str]:
        """
        Converts the image to a list of ASCII strings.

        Retrieves and returns only the background characters representing 
        the image, ignoring edges.

        Returns
        --------
        list[str]
            A list of strings where each string represents a row of the ASCII image.
        """
        return self.get_backgrounds()


class Video(ascii_base.Video):
    """
    Video class for new skool mode ASCII representation.

    Inherits from ascii_base.Video and utilizes the new skool mode Image class
    to process video frames.
    """

    def __init__(
        self,
        path: str,
        width: Union[int, None] = None,
        height: Union[int, None] = None,
        fps: int = 10,
    ) -> None:
        """
        Initializes the Video instance for new skool mode processing.

        Parameters
        -----------
        path : str
            The file path to the input video.
        width : Union[int, None]
            The desired width of the output video. If None, it is calculated automatically.
        height : Union[int, None]
            The desired height of the output video. If None, it is calculated automatically.
        fps : int
            The frames per second to process the video at (default is 10).
        """
        super().__init__(path, Image, width, height, fps)
