"""
Base module providing the core abstract classes for ASCII art generation.

This module contains the foundational Image and Video classes, implementing
shared functionality such as edge detection, background quantization, and
file I/O operations for the different ASCII generation modes.
"""

import pathlib
import sys
import time
from abc import ABC, abstractmethod
from typing import Any, Callable, List, Optional, Tuple
import multiprocessing

import cv2
import numpy as np
import PIL.Image
import PIL.ImageDraw
import PIL.ImageFont
import PIL.ImageOps
from moviepy import VideoFileClip
from tqdm import tqdm

if sys.version_info < (3, 10):
    import importlib_resources as resources
else:
    from importlib import resources

__all__ = ["Image", "Video"]


class Image(ABC):
    """
    Abstract base class representing an image for ASCII conversion.

    Provides core methods to calculate backgrounds based on luminosity and 
    edges based on gradients. Subclasses must implement the `to_list` method 
    to define the final ASCII representation.
    """

    SQUARE_FONT = resources.files("ascii_art_python.assets.fonts").joinpath(
        "KreativeSquareSM.ttf"
    )
    MONOSPACE_FONT = resources.files("ascii_art_python.assets.fonts").joinpath(
        "GoogleSansCode-Regular.ttf"
    )

    DEFAULT_BG_CHARS = ["@", "$", "&", "#", "{", "*", "(", "=", ";", ":", ".", " "]
    DEFAULT_EDGE_CHARS = ["|", "/", "-", "\\"]

    def __init__(
        self,
        image: PIL.Image.Image,
        height: Optional[int] = None,
        width: Optional[int] = None,
    ) -> None:
        """
        Initializes the base Image instance.

        Parameters
        -----------
        image : PIL.Image.Image
            The source image to be processed.
        height : Optional[int]
            The target height for the output image. If None, it scales proportionally
            or maintains the original height depending on the width parameter.
        width : Optional[int]
            The target width for the output image. If None, it scales proportionally
            or maintains the original width depending on the height parameter.
        """
        if not isinstance(image, PIL.Image.Image):
            raise TypeError("image must be a PIL.Image.Image object")

        self.__source = image.copy()

        if height is None and width is None:
            self.width, self.height = self.__source.size
        elif height is not None and width is None:
            self.height = height
            self.width = int(
                self.height * self.__source.size[0] / self.__source.size[1]
            )
        elif height is None and width is not None:
            self.width = width
            self.height = int(
                self.width * self.__source.size[1] / self.__source.size[0]
            )
        elif height is not None and width is not None:
            self.height = height
            self.width = width

    @property
    def width(self) -> int:
        return self._width

    @width.setter
    def width(self, value: int):
        if not isinstance(value, int):
            raise TypeError("width must be an int")
        if value < 0:
            raise ValueError("width must be a positive integer")
        self._width = value

    @property
    def height(self) -> int:
        return self._height

    @height.setter
    def height(self, value: int):
        if not isinstance(value, int):
            raise TypeError("height must be an int")
        if value < 0:
            raise ValueError("height must be a positive integer")
        self._height = value

    def get_backgrounds(self, bg_chars: Optional[List[str]] = None, better_contrast: bool = True) -> List[str]:
        """
        Calculates the background ASCII characters based on image luminosity.

        Converts the image to grayscale and maps the pixel intensities to
        the provided list of characters.

        Parameters
        -----------
        bg_chars : Optional[List[str]]
            A list of single characters ordered by visual density. 
            If None, the default background characters are used.
        better_contrast : bool
            If True, the program will increase the contrast to improve the result.

        Returns
        --------
        List[str]
            A list of strings, where each string represents a row of 
            the background ASCII image.
        """
        if bg_chars is None:
            bg_chars = self.DEFAULT_BG_CHARS
        if not isinstance(bg_chars, list):
            raise TypeError("bg_chars must be a list")
        if not all(isinstance(char, str) for char in bg_chars):
            raise ValueError("bg_chars must be a list of strings")
        if not all(len(char) == 1 for char in bg_chars):
            raise ValueError("bg_chars must be a list of strings of length 1")
        if not isinstance(better_contrast, bool):
            raise TypeError("better_contrast must be a bool")

        image = self.__source.convert("L").resize((self.width, self.height))
        if better_contrast:
            image = PIL.ImageOps.autocontrast(image, 1)

        conversion_factor = len(bg_chars) / 256
        img_array = np.array(image)
        indices = (img_array * conversion_factor).astype(int)
        np_bg_chars = np.array(bg_chars)
        return ["".join(np_bg_chars[row]) for row in indices]

    def get_edges(
        self, edge_chars: Optional[List[str]] = None, color_edges: bool = False
    ) -> List[str]:
        """
        Detects image edges and maps them to directional ASCII characters.

        Uses Canny edge detection and Sobel filters to find edges and their
        angles, mapping them to the corresponding directional characters.

        Parameters
        -----------
        edge_chars : Optional[List[str]]
            A list of exactly 4 single characters representing vertical, 
            diagonal-up, horizontal, and diagonal-down edges respectively. 
            If None, default edge characters are used.
        color_edges : bool
            If True, performs edge detection on LAB color channels to catch 
            isoluminant edges (better quality but slower). If False, uses 
            grayscale edge detection (faster, recommended for videos).

        Returns
        --------
        List[str]
            A list of strings, where each string represents a row of 
            the foreground ASCII edges.
        """
        if edge_chars is None:
            edge_chars = self.DEFAULT_EDGE_CHARS
        if not isinstance(edge_chars, list):
            raise TypeError("edge_chars must be a list")
        if len(edge_chars) != 4:
            raise ValueError("edge_chars must be a list of 4 characters")
        if not all(isinstance(char, str) for char in edge_chars):
            raise ValueError("edge_chars must be a list of strings")
        if not all(len(char) == 1 for char in edge_chars):
            raise ValueError("edge_chars must be a list of strings of length 1")
        if not isinstance(color_edges, bool):
            raise TypeError("color_edges must be a bool")

        img_pil = self.__source.convert("RGB").resize((self.width, self.height))
        img_rgb = np.array(img_pil)

        if color_edges:
            img_lab = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2LAB)
            l_chan, a_chan, b_chan = cv2.split(img_lab)
            edges_l = cv2.Canny(l_chan, 50, 150)
            edges_a = cv2.Canny(a_chan, 20, 80)
            edges_b = cv2.Canny(b_chan, 20, 80)
            edge_mask = (edges_l | edges_a | edges_b) == 255
            sobel_target = l_chan
        else:
            img_gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
            edges_gray = cv2.Canny(img_gray, 50, 150)
            edge_mask = edges_gray == 255
            sobel_target = img_gray

        sobel_x = cv2.Sobel(sobel_target, cv2.CV_64F, 1, 0)
        sobel_y = cv2.Sobel(sobel_target, cv2.CV_64F, 0, 1)
        angles = np.degrees(np.arctan2(sobel_y, sobel_x)) % 180

        char_matrix = np.full((self.height, self.width), " ", dtype=object)
        char_matrix[edge_mask & ((angles >= 67.5) & (angles < 112.5))] = edge_chars[2]
        char_matrix[edge_mask & ((angles >= 22.5) & (angles < 67.5))] = edge_chars[1]
        char_matrix[edge_mask & ((angles >= 112.5) & (angles < 157.5))] = edge_chars[3]
        char_matrix[edge_mask & ((angles < 22.5) | (angles >= 157.5))] = edge_chars[0]

        return ["".join(row) for row in char_matrix]

    @abstractmethod
    def to_list(self, **kwargs: Any) -> List[str]:
        """
        An abstract method for converting the image into a list of ASCII strings.

        Accepts additional parameters via kwargs depending on the mode.

        Returns
        --------
        List[str]
            A list of ASCII strings representing the fully processed image.
        """

    def to_image(self, font_size: int = 20) -> PIL.Image.Image:
        """
        Renders the ASCII text representation back into a PIL image.

        Parameters
        -----------
        font_size : int
            The size of the font to use when drawing the characters (default is 20).

        Returns
        --------
        PIL.Image.Image
            A new PIL Image object containing the rendered ASCII text.
        """
        if not isinstance(font_size, int):
            raise TypeError("font_size must be an int")
        if font_size < 0:
            raise ValueError("font_size must be a positive integer")
        font = PIL.ImageFont.truetype(self.SQUARE_FONT, font_size)

        size_export = (self.width * font_size, self.height * font_size)

        output_image = PIL.Image.new("L", size_export, color=255)
        draw = PIL.ImageDraw.Draw(output_image)

        for i, line in enumerate(self.to_list()):
            draw.text((0, i * font_size), line, fill=0, font=font)
        return output_image

    def get_alternate_lines(self) -> str:
        """
        Retrieves every other line of the generated ASCII text.

        Useful for rendering in environments (like standard terminals) 
        where character aspect ratio makes the image appear vertically stretched.

        Returns
        --------
        str
            A single string containing every alternate line separated by newlines.
        """
        return "\n".join(self.to_list()[::2])

    def __str__(self) -> str:
        return "\n".join(self.to_list())

    @classmethod
    def from_path(
        cls, path: str, height: Optional[int] = None, width: Optional[int] = None
    ) -> "Image":
        """
        Instantiates an Image object from a file path.

        Parameters
        -----------
        path : str
            The system path to the image file.
        height : Optional[int]
            The desired output height.
        width : Optional[int]
            The desired output width.

        Returns
        --------
        Image
            A new instance of the Image class representing the loaded file.
        """
        if not isinstance(path, str):
            raise TypeError("path must be a string")
        if not pathlib.Path.is_file(pathlib.Path(path)):
            raise ValueError("path must be a valid file path")
        return cls(PIL.Image.open(path), height, width)

    @classmethod
    def from_string(cls, content: str, font_size: int = 15) -> "Image":
        """
        Instantiates an Image object directly from a text string.

        Renders the provided string onto an internal canvas to be processed 
        as an image object.

        Parameters
        -----------
        content : str
            The multi-line string text to be converted.
        font_size : int
            The font size used for rendering the string to an internal image canvas.

        Returns
        --------
        Image
            A new instance of the Image class generated from the string.
        """
        if not isinstance(content, str):
            raise TypeError("content must be a string")
        if not isinstance(font_size, int):
            raise TypeError("font_size must be an int")
        if font_size <= 0:
            raise ValueError("font_size must be a positive integer")

        content_list = content.split("\n")

        font = PIL.ImageFont.truetype(Image.MONOSPACE_FONT, font_size)

        longest_line = max(content_list, key=len)

        text_width = int(font.getlength(longest_line))

        size_export = (text_width, len(content_list) * font_size)

        output_image = PIL.Image.new("L", size_export, color=255)
        draw = PIL.ImageDraw.Draw(output_image)

        for i, s in enumerate(content_list):
            draw.text((0, i * font_size), s, fill=0, font=font)

        return cls(output_image, width=text_width, height=len(content_list) * font_size)

    def export(self, filename: str = "mika_export", font_size: int = 15):
        """
        Exports the rendered ASCII image to a PNG file.

        Parameters
        -----------
        filename : str
            The base name of the file to save (without the .png extension).
            Default is "mika_export".
        """
        if not isinstance(filename, str):
            raise TypeError("filename must be a string")
        if pathlib.Path.is_file(pathlib.Path(filename + ".png")):
            raise ValueError("file must not exist")
        self.to_image(font_size = font_size).save(f"{filename}.png")

def _process_frame_worker(data_tuple: Tuple) -> np.ndarray:
    frame, out_width, out_height, font_size = data_tuple
    pil_img = frame.to_image(font_size = font_size)
    if pil_img.size != (out_width, out_height):
        pil_img = pil_img.resize((out_width, out_height))
    return np.array(pil_img)

class Video:
    """
    Base class representing a video for ASCII conversion.

    Handles frame-by-frame extraction via OpenCV, processes frames using 
    the provided Image class format, and allows exporting or playing 
    the result in the terminal.
    """

    @staticmethod
    def transfer_audio(
        source_video_path: str, target_video_path: str, output_path: str
    ) -> None:
        """
        Extracts audio from a source video and overlays it onto a target video.

        Parameters
        -----------
        source_video_path : str
            The file path to the original video containing the desired audio.
        target_video_path : str
            The file path to the video (usually the ASCII output) receiving the audio.
        output_path : str
            The file path where the final combined video will be saved.
        """
        if not isinstance(source_video_path, str):
            raise TypeError("source_video_path must be a string")
        if not isinstance(target_video_path, str):
            raise TypeError("target_video_path must be a string")
        if not isinstance(output_path, str):
            raise TypeError("output_path must be a string")
        if not pathlib.Path.is_file(pathlib.Path(source_video_path)):
            raise ValueError("source_video_path must be a valid file path")
        if not pathlib.Path.is_file(pathlib.Path(target_video_path)):
            raise ValueError("target_video_path must be a valid file path")
        if pathlib.Path.is_file(pathlib.Path(output_path)):
            raise ValueError("output_path must not exist")

        with VideoFileClip(source_video_path) as source_video, VideoFileClip(target_video_path) as target_video:
            audio = source_video.audio
            final_video = target_video.with_audio(audio)

            final_video.write_videofile(
                output_path,
                codec="libx264",
                audio_codec="aac",
                fps=target_video.fps,
                logger=None,
            )

            final_video.close()

    def __init__(
        self,
        path: str,
        cls_image: type["Image"],
        width: Optional[int] = None,
        height: Optional[int] = None,
        fps: int = 10,
    ) -> None:
        """
        Initializes the base Video instance.

        Parameters
        -----------
        path : str
            The file path to the input video.
        cls_image : type[Image]
            The specific Image class (e.g., full_mode.Image) used to process 
            each frame of the video.
        width : Optional[int]
            The target width for the output frames.
        height : Optional[int]
            The target height for the output frames.
        fps : int
            The maximum frames per second for processing and exporting.
        """
        if not pathlib.Path.is_file(pathlib.Path(path)):
            raise ValueError("path must be a valid file path")
        if not isinstance(fps, int) or fps <= 0:
            raise ValueError("fps must be a positive integer")

        self.cls_image = cls_image
        self.path = path
        self.max_fps = fps

        temp_cap = cv2.VideoCapture(self.path)
        if not temp_cap.isOpened():
            raise ValueError(f"Error: Unable to open the video at '{self.path}'")

        self._cached_fps = temp_cap.get(cv2.CAP_PROP_FPS)
        self._total_frames = int(temp_cap.get(cv2.CAP_PROP_FRAME_COUNT))

        success, frame = temp_cap.read()
        temp_cap.release()

        if not success:
            raise ValueError("Error: Unable to read video frames to determine size.")

        image_test = self.cls_image(
            PIL.Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)),
            width = width,
            height = height
        )
        self.width = image_test.width
        self.height = image_test.height

        self._cap = None
        self.__frame_skip = max(1, int(self._cached_fps / self.max_fps))
        self.__frame_count = 0

    def __enter__(self):
        if self._cap is not None:
            self._cap.release()
        self._cap = cv2.VideoCapture(self.path)
        if not self._cap.isOpened():
            raise ValueError(f"Error: Unable to open the video at '{self.path}'")
        self.__frame_count = 0
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    @property
    def fps(self) -> float:
        return self._cached_fps

    def __len__(self) -> int:
        return int(self._total_frames / self.__frame_skip)

    @property
    def width(self) -> int:
        return self._width

    @width.setter
    def width(self, value: int):
        if not isinstance(value, int):
            raise TypeError("width must be an int")
        if value < 0:
            raise ValueError("width must be a positive integer")
        self._width = value

    @property
    def height(self) -> int:
        return self._height

    @height.setter
    def height(self, value: int):
        if not isinstance(value, int):
            raise TypeError("height must be an int")
        if value < 0:
            raise ValueError("height must be a positive integer")
        self._height = value

    def __iter__(self) -> "Video":
        if self._cap is None or not self._cap.isOpened():
            self._cap = cv2.VideoCapture(self.path)
        self.__frame_count = 0
        return self

    def __next__(self) -> Any:
        if self._cap is None:
            raise StopIteration

        while True:
            success, frame = self._cap.read()

            if not success:
                self._cap.release()
                self._cap = None
                raise StopIteration

            if self.__frame_count % self.__frame_skip == 0:
                result_frame = self.cls_image(
                    PIL.Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)),
                    width=self.width,
                    height=self.height,
                )
                self.__frame_count += 1
                return result_frame

            self.__frame_count += 1

    def __del__(self) -> None:
        if hasattr(self, "_cap") and self._cap is not None:
            self._cap.release()

    def export(self, filename: str = "mika_export", sound: bool = False, font_size: int = 12) -> None:
        """
        Exports the processed ASCII video to an mp4 file.

        Iterates through the video frames, renders them as images, and writes
        them to a new video file. Can optionally transfer the audio track.

        Parameters
        -----------
        filename : str
            The base name for the exported video file (without .mp4 extension).
        sound : bool
            If True, extracts the audio from the source video and adds it 
            to the generated ASCII video.
        """
        if not isinstance(filename, str):
            raise TypeError("filename must be a string")
        if not isinstance(sound, bool):
            raise TypeError("sound must be a bool")
        if pathlib.Path.is_file(pathlib.Path(filename + ".mp4")):
            raise ValueError("filename must not exist")
        if not isinstance(font_size, int):
            raise TypeError("font_size must be an int")
        if font_size <= 0:
            raise ValueError("font_size must be a positive integer")

        out_width = self.width * font_size
        out_height = self.height * font_size

        if out_width % 2 != 0:
            out_width += 1
        if out_height % 2 != 0:
            out_height += 1
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(
            filename + ".mp4",
            fourcc,
            self.fps / max(1, int(self.fps / self.max_fps)),
            (out_width, out_height),
            False,
        )

        with self:
            frame_data_generator = ((frame, out_width, out_height, font_size) for frame in self)
            with multiprocessing.Pool() as pool:
                for tab in tqdm(pool.imap(_process_frame_worker, frame_data_generator, chunksize = 20), "Exporting frames", total=len(self)):
                    out.write(tab)

        out.release()

        if sound:
            print("▶ Adding audio...")
            self.transfer_audio(self.path, filename + ".mp4", filename + "_audio.mp4")

    def print_in_terminal(self, func_print: Callable[[str], None] = print) -> None:
        """
        Plays the ASCII video directly within the terminal output.

        Uses the provided print function to render alternating lines of 
        each frame to avoid excessive vertical stretching in standard terminals.

        Parameters
        -----------
        func_print : Callable[[str], None]
            The print function used to output the text strings. Defaults to 
            the built-in Python print function.
        """
        if not callable(func_print):
            raise TypeError("func_print must be a callable")

        actual_frame_skip = max(1, int(self.fps / self.max_fps))
        effective_fps = self.fps / actual_frame_skip

        frame_duration = 1.0 / effective_fps

        with self:
            start_time = time.perf_counter()

            for i, frame in enumerate(self):
                expected_time = start_time + (i * frame_duration)

                sleep_time = expected_time - time.perf_counter()

                if sleep_time > 0:
                    time.sleep(sleep_time)

                func_print(frame.get_alternate_lines())
