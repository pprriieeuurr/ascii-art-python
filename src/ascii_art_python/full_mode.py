"""
Full mode module for ASCII generation.

This module provides classes to process images and videos in full mode,
combining backgrounds and edges for detailed ASCII representation.
"""

from typing import Optional, Any, List

from . import ascii_base

__all__ = ["Image", "Video"]


class Image(ascii_base.Image):
    """
    Image class for full mode ASCII representation.

    Inherits from ascii_base.Image and implements the conversion logic
    combining background characters and foreground edges.
    """

    def to_list(self, better_contrast: bool = True, color_edges: bool = False, **kwargs: Any) -> List[str]:
        """
        Converts the image to a list of ASCII strings.

        Combines the background characters and edge characters. If an edge
        character is empty (" "), it uses the corresponding background character.

        Parameters
        -----------
        better_contrast : bool
            If True, the program will increase the contrast to improve the result.
        color_edges : bool
            If True, performs edge detection on LAB color channels to catch 
            isoluminant edges (better quality but slower). If False, uses 
            grayscale edge detection (faster, recommended for videos).

        Returns
        --------
        List[str]
            A list of strings where each string represents a row of the ASCII image.
        """
        backgrounds = self.get_backgrounds(better_contrast = better_contrast)
        edges = self.get_edges(color_edges = color_edges)
        result = [""] * len(edges)
        for i, e in enumerate(edges):
            for j, f in enumerate(e):
                result[i] += f if f != " " else backgrounds[i][j]
        return result


class Video(ascii_base.Video):
    """
    Video class for full mode ASCII representation.

    Inherits from ascii_base.Video and utilizes the full mode Image class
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
        Initializes the Video instance for full mode processing.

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
