"""
A core module providing the essential classes for generating ASCII art.

This module contains the Image and Video classes, which implement
all the necessary features, such as edge detection, background quantification, and
file I/O operations for the various ASCII generation modes.
"""

import multiprocessing
import pathlib
import sys
import time
from typing import Callable, Optional, Tuple
import shutil

import cv2
import numpy as np
import PIL.Image
import PIL.ImageDraw
import PIL.ImageFont
import PIL.ImageOps

from tqdm import tqdm

if sys.version_info >= (3, 9):
    from moviepy import VideoFileClip

if sys.version_info < (3, 10):
    import importlib_resources as resources
else:
    from importlib import resources

from ._compat import SOUNDADD_COMPATIBILITY, CURRENT_VERSION, CompatibilityError

__all__ = ["Image", "Video"]

def _fit_terminal_by_ratio(original_ratio: float) -> Tuple[int, int]:
    terminal_size = shutil.get_terminal_size()
    terminal_ratio = terminal_size.columns / (terminal_size.lines * 2)
    if original_ratio > terminal_ratio:
        width = terminal_size[0]
        height = int(width / original_ratio)
    else:
        height = terminal_size[1] * 2
        width = int(height * original_ratio)
    return width, height

class Image:
    """
    Class representing an image for ASCII conversion.

    This class handles a single image, computing background quantization
    and edge detection to generate an ASCII representation. It supports
    exporting to NumPy arrays, strings, or rendering back into a PIL Image.
    """

    SQUARE_FONT = resources.files("ascii_art_python.assets.fonts").joinpath(
        "KreativeSquareSM.ttf"
    )
    MONOSPACE_FONT = resources.files("ascii_art_python.assets.fonts").joinpath(
        "GoogleSansCode-Regular.ttf"
    )

    DEFAULT_BG_CHARS = np.array(
        ["@", "$", "&", "#", "{", "*", "(", "=", ";", ":", ".", " "], dtype="U1"
    )
    DEFAULT_EDGE_CHARS = np.array(["|", "/", "-", "\\"], dtype="U1")

    def __init__(
        self,
        image: PIL.Image.Image,
        height: Optional[int] = None,
        width: Optional[int] = None,
    ) -> None:
        """
        Initializes an Image instance.

        Parameters
        ----------
        image : PIL.Image.Image
            The source PIL Image object to be converted.
        height : Optional[int]
            The desired output height in characters. If None, it is calculated
            to maintain the aspect ratio based on the width, or defaults to the original height.
        width : Optional[int]
            The desired output width in characters. If None, it is calculated
            to maintain the aspect ratio based on the height, or defaults to the original width.
        """
        if not isinstance(image, PIL.Image.Image):
            raise TypeError("image must be a PIL.Image.Image object")

        self._source = image.copy()

        if height is None and width is None:
            self.width, self.height = self._source.size
        elif height is not None and width is None:
            self.height = height
            self.width = int(self.height * self._source.size[0] / self._source.size[1])
        elif height is None and width is not None:
            self.width = width
            self.height = int(self.width * self._source.size[1] / self._source.size[0])
        elif height is not None and width is not None:
            self.height = height
            self.width = width

    @property
    def width(self) -> int:
        """
        The width of the ASCII representation in characters.
        """
        return self._width

    @width.setter
    def width(self, value: int) -> None:
        if not isinstance(value, int):
            raise TypeError("width must be an int")
        if value < 0:
            raise ValueError("width must be a positive integer")
        self._width = value

    @property
    def height(self) -> int:
        """
        The height of the ASCII representation in characters.
        """
        return self._height

    @height.setter
    def height(self, value: int) -> None:
        if not isinstance(value, int):
            raise TypeError("height must be an int")
        if value < 0:
            raise ValueError("height must be a positive integer")
        self._height = value

    def fit_terminal(self) -> None:
        """
        Resize the image so that it fits perfectly on the terminal when printed.
        """
        self.width, self.height = _fit_terminal_by_ratio(self.width / self.height)

    def _get_background_values(
        self, nb_chars: int, better_contrast: bool = True
    ) -> np.typing.NDArray[np.uint8]:
        image = self._source
        if better_contrast:
            image = PIL.ImageOps.autocontrast(image, 1)
        image = image.convert("L").resize((self.width, self.height))
        img_arr = np.array(image)
        scale = 256 / nb_chars
        mapped = np.clip(img_arr / scale, 0, nb_chars - 1)
        return mapped.astype(np.uint8)

    def _get_chars_background(
        self,
        chars: Optional[np.typing.NDArray[np.str_]] = None,
        better_contrast: bool = True,
    ) -> np.typing.NDArray[np.str_]:
        if chars is None:
            chars = self.DEFAULT_BG_CHARS
        values = self._get_background_values(len(chars), better_contrast)
        return chars[values]

    def _get_edges(
        self, chars: Optional[np.typing.NDArray[np.str_]] = None
    ) -> np.typing.NDArray[np.str_]:
        if chars is None:
            chars = self.DEFAULT_EDGE_CHARS
        img_pil = self._source.convert("L").resize((self.width, self.height))
        img_gray = np.array(img_pil)

        edges_gray = cv2.Canny(img_gray, 50, 150)
        edge_mask = edges_gray == 255

        sobel_x = cv2.Sobel(img_gray, cv2.CV_64F, 1, 0)
        sobel_y = cv2.Sobel(img_gray, cv2.CV_64F, 0, 1)
        angles = np.degrees(np.arctan2(sobel_y, sobel_x)) % 180

        char_matrix = np.full((self.height, self.width), " ", dtype="U1")
        char_matrix[edge_mask & ((angles >= 67.5) & (angles < 112.5))] = chars[2]
        char_matrix[edge_mask & ((angles >= 22.5) & (angles < 67.5))] = chars[1]
        char_matrix[edge_mask & ((angles >= 112.5) & (angles < 157.5))] = chars[3]
        char_matrix[edge_mask & ((angles < 22.5) | (angles >= 157.5))] = chars[0]

        return char_matrix

    def to_ndarray(
        self, old_skool: bool = True, new_skool: bool = True
    ) -> np.typing.NDArray[np.str_]:
        """
        Converts the processed image into a NumPy array of characters.

        Parameters
        ----------
        old_skool : bool
            If True, applies edge detection to render outlines using edge characters.
        new_skool : bool
            If True, applies background quantization to render shades using background characters.

        Returns
        -------
        np.typing.NDArray[np.str_]
            A 2D NumPy array containing the ASCII characters.
        """
        if not isinstance(old_skool, bool):
            raise TypeError("old_skool must be a bool")
        if not isinstance(new_skool, bool):
            raise TypeError("new_skool must be a bool")

        ret = np.full((self.height, self.width), " ", dtype="U1")
        if old_skool:
            ret = np.where(ret == " ", self._get_edges(), ret)
        if new_skool:
            ret = np.where(
                ret == " ", self._get_chars_background(better_contrast=True), ret
            )
        return ret

    def to_image(
        self, old_skool: bool = True, new_skool: bool = True, font_size: int = 20
    ) -> PIL.Image.Image:
        """
        Renders the ASCII text representation back into a PIL image.

        Parameters
        ----------
        old_skool : bool
            If True, includes edge characters in the output.
        new_skool : bool
            If True, includes background characters in the output.
        font_size : int
            The size of the font to use when drawing the characters (default is 20).

        Returns
        -------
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

        for i, line in enumerate(self.to_ndarray(old_skool, new_skool)):
            draw.text((0, i * font_size), "".join(line), fill=0, font=font)
        return output_image

    def to_string(
        self, old_skool: bool = True, new_skool: bool = True, one_on_two: bool = False
    ) -> str:
        """
        Converts the image into a multi-line ASCII string.

        Parameters
        ----------
        old_skool : bool
            If True, includes edge characters in the output.
        new_skool : bool
            If True, includes background characters in the output.
        one_on_two : bool
            If True, halves the height of the output by taking every other line.
            Useful for displaying in standard terminal environments where characters
            are usually twice as tall as they are wide.

        Returns
        -------
        str
            The ASCII representation of the image as a single multi-line string.
        """
        if one_on_two:
            original_height = self.height
            self.height //= 2
        ret = "\n".join(
            ["".join(line) for line in self.to_ndarray(old_skool, new_skool)]
        )
        if one_on_two:
            self.height = original_height
        return ret

    def __str__(self) -> str:
        return self.to_string(one_on_two=True)

    @classmethod
    def from_path(
        cls, path: str, height: Optional[int] = None, width: Optional[int] = None
    ) -> "Image":
        """
        Instantiates an Image object from a file path.

        Parameters
        ----------
        path : str
            The system path to the image file.
        height : Optional[int]
            The desired output height.
        width : Optional[int]
            The desired output width.

        Returns
        -------
        Image
            A new instance of the Image class representing the loaded file.
        """
        if not isinstance(path, str):
            raise TypeError("path must be a string")
        if not pathlib.Path.is_file(pathlib.Path(path)):
            raise FileNotFoundError("path must be a valid file path")
        return cls(PIL.Image.open(path), height, width)

    @classmethod
    def from_string(cls, content: str, font_size: int = 15) -> "Image":
        """
        Instantiates an Image object directly from a text string.

        Renders the provided string onto an internal canvas to be processed
        as an image object.

        Parameters
        ----------
        content : str
            The multi-line string text to be converted.
        font_size : int
            The font size used for rendering the string to an internal image canvas.

        Returns
        -------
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

    def export(
        self,
        filename: str = "mika_export",
        font_size: int = 15,
        old_skool: bool = True,
        new_skool: bool = True,
    ) -> None:
        """
        Exports the rendered ASCII image to a PNG file.

        Parameters
        ----------
        filename : str
            The base name of the file to save (without the .png extension).
            Default is "mika_export".
        font_size : int
            The font size used for rendering the string to the image (default is 15).
        old_skool : bool
            If True, includes edge characters in the output.
        new_skool : bool
            If True, includes background characters in the output.
        """
        if not isinstance(filename, str):
            raise TypeError("filename must be a string")
        if pathlib.Path.is_file(pathlib.Path(filename + ".png")):
            raise FileExistsError("file must not exist")
        self.to_image(
            font_size=font_size, old_skool=old_skool, new_skool=new_skool
        ).save(f"{filename}.png")


def _process_frame_worker(data_tuple: Tuple) -> np.ndarray:
    frame, out_width, out_height, font_size, old_skool, new_skool = data_tuple
    pil_img = frame.to_image(
        font_size=font_size, old_skool=old_skool, new_skool=new_skool
    )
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
        ----------
        source_video_path : str
            The file path to the original video containing the desired audio.
        target_video_path : str
            The file path to the video (usually the ASCII output) receiving the audio.
        output_path : str
            The file path where the final combined video will be saved.
        """
        if not SOUNDADD_COMPATIBILITY:
            raise CompatibilityError(
                f"Unsupported version: You are using Python {CURRENT_VERSION.major}.{CURRENT_VERSION.minor}."
                "This method requires a Python version higher than or equal to 3.9."
            )
        if not isinstance(source_video_path, str):
            raise TypeError("source_video_path must be a string")
        if not isinstance(target_video_path, str):
            raise TypeError("target_video_path must be a string")
        if not isinstance(output_path, str):
            raise TypeError("output_path must be a string")
        if not pathlib.Path.is_file(pathlib.Path(source_video_path)):
            raise FileNotFoundError("source_video_path must be a valid file path")
        if not pathlib.Path.is_file(pathlib.Path(target_video_path)):
            raise FileNotFoundError("target_video_path must be a valid file path")
        if pathlib.Path.is_file(pathlib.Path(output_path)):
            raise FileExistsError("output_path must not exist")

        with \
            VideoFileClip(source_video_path) as source_video, \
            VideoFileClip(target_video_path) as target_video:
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
        width: Optional[int] = None,
        height: Optional[int] = None,
        wanted_fps: int = 10,
    ) -> None:
        """
        Initializes the base Video instance.

        Parameters
        ----------
        path : str
            The file path to the input video.
        width : Optional[int]
            The target width for the output frames.
        height : Optional[int]
            The target height for the output frames.
        wanted_fps : int
            The wanted frames per second for processing and exporting.
        """
        if not pathlib.Path.is_file(pathlib.Path(path)):
            raise FileNotFoundError("path must be a valid file path")
        if not isinstance(wanted_fps, int):
            raise TypeError("wanted_fps must be a positive integer")
        if wanted_fps <= 0:
            raise ValueError("wanted_fps must be a positive integer")

        self.path = path
        self.wanted_fps = wanted_fps

        temp_cap = cv2.VideoCapture(self.path)
        if not temp_cap.isOpened():
            raise ValueError(f"Error: Unable to open the video at '{self.path}'")

        self._cached_fps = temp_cap.get(cv2.CAP_PROP_FPS)
        self._total_frames = int(temp_cap.get(cv2.CAP_PROP_FRAME_COUNT))

        success, frame = temp_cap.read()
        temp_cap.release()

        if not success:
            raise ValueError("Error: Unable to read video frames to determine size.")

        image_test = Image(
            PIL.Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)),
            width=width,
            height=height,
        )
        self._original_size = (image_test.width, image_test.height)

        self.width = image_test.width
        self.height = image_test.height

        self._cap = None
        self._frame_skip = max(1, int(self._cached_fps / self.wanted_fps))
        self._frame_count = 0

    def fit_terminal(self) -> None:
        """
        Resize the video so that it fits perfectly on the terminal when printed.
        """
        self.width, self.height = _fit_terminal_by_ratio(self._original_size[0] / self._original_size[1])

    def __enter__(self):
        if self._cap is not None:
            self._cap.release()
        self._cap = cv2.VideoCapture(self.path)
        if not self._cap.isOpened():
            raise ValueError(f"Error: Unable to open the video at '{self.path}'")
        self._frame_count = 0
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    @property
    def fps(self) -> float:
        """
        The effective frames per second (FPS) of the processed video.
        """
        return self._cached_fps / max(1, int(self._cached_fps / self.wanted_fps))

    def __len__(self) -> int:
        return int(self._total_frames / self._frame_skip)

    @property
    def width(self) -> int:
        """
        The target width of the video frames in characters.
        """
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
        """
        The target height of the video frames in characters.
        """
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
        self._frame_count = 0
        return self

    def __next__(self) -> Image:
        if self._cap is None:
            raise StopIteration

        while True:
            success = self._cap.grab()

            if not success:
                self._cap.release()
                self._cap = None
                raise StopIteration

            if self._frame_count % self._frame_skip == 0:
                success_retrieve, frame = self._cap.retrieve()
                if not success_retrieve:
                    self._cap.release()
                    self._cap = None
                    raise StopIteration
                result_frame = Image(
                    PIL.Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)),
                    width=self.width,
                    height=self.height,
                )
                self._frame_count += 1
                return result_frame

            self._frame_count += 1

    def __del__(self) -> None:
        if hasattr(self, "_cap") and self._cap is not None:
            self._cap.release()

    def export(
        self,
        filename: str,
        sound: bool = False,
        font_size: int = 12,
        old_skool: bool = True,
        new_skool: bool = True,
        multicore: bool = True
    ) -> None:
        """
        Exports the processed ASCII video to an mp4 file.

        Iterates through the video frames, renders them as images, and writes
        them to a new video file. Can optionally transfer the audio track.

        Parameters
        ----------
        filename : str
            The base name for the exported video file (without .mp4 extension).
        sound : bool
            If True, extracts the audio from the source video and adds it
            to the generated ASCII video.
        font_size : int
            The font size used when rendering frames into images.
        old_skool : bool
            If True, includes edge characters in the output.
        new_skool : bool
            If True, includes background characters in the output.
        """
        if sound and not SOUNDADD_COMPATIBILITY:
            raise CompatibilityError(
                f"Unsupported version: You are using Python {CURRENT_VERSION.major}.{CURRENT_VERSION.minor}."
                "This method with the sound parameter set to True requires a Python version higher than or equal to 3.9."
            )
        if not isinstance(filename, str):
            raise TypeError("filename must be a string")
        if not isinstance(sound, bool):
            raise TypeError("sound must be a bool")
        if pathlib.Path.is_file(pathlib.Path(filename + ".mp4")):
            raise FileExistsError("filename must not exist")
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
            self.fps,
            (out_width, out_height),
            False,
        )

        with self:
            frame_data_generator = (
                (frame, out_width, out_height, font_size, old_skool, new_skool)
                for frame in self
            )
            if multicore:
                with multiprocessing.Pool() as pool:
                    for tab in tqdm(
                        pool.imap(
                            _process_frame_worker, frame_data_generator, chunksize = 20
                        ),
                        "Exporting frames",
                        total=len(self),
                    ):
                        out.write(tab)
            else:
                for tab in tqdm(
                    frame_data_generator,
                    "Exporting frames",
                    total=len(self),
                ):
                    out.write(_process_frame_worker(tab))

        out.release()

        if sound:
            print("▶ Adding audio...")
            self.transfer_audio(self.path, filename + ".mp4", filename + "_audio.mp4")

    def print_in_terminal(
        self,
        old_skool: bool = True,
        new_skool: bool = True,
        func_print: Callable[[str], None] = print,
        auto_fit: bool = True,
    ) -> None:
        """
        Plays the ASCII video directly within the terminal output.

        Uses the provided print function to render alternating lines of
        each frame to avoid excessive vertical stretching in standard terminals.

        Parameters
        ----------
        old_skool : bool
            If True, includes edge characters in the output.
        new_skool : bool
            If True, includes background characters in the output.
        func_print : Callable[[str], None]
            The print function used to output the text strings. Defaults to
            the built-in Python print function.
        auto_fit : bool
            If True, the video will be automatically resized to fit the
            terminal perfectly.
        """
        if not callable(func_print):
            raise TypeError("func_print must be a callable")
        if not isinstance(auto_fit, bool):
            raise TypeError("auto_fit must be a bool")
        frame_duration = 1.0 / self.fps
        if auto_fit:
            self.fit_terminal()
        with self:
            start_time = time.perf_counter()
            for i, frame in enumerate(self):
                expected_time = start_time + (i * frame_duration)
                sleep_time = expected_time - time.perf_counter()
                if sleep_time < 0:
                    continue
                if auto_fit and sleep_time > 0:
                    self.fit_terminal()
                    sleep_time = expected_time - time.perf_counter()
                if sleep_time > 0:
                    time.sleep(sleep_time)
                frame.DEFAULT_BG_CHARS = frame.DEFAULT_BG_CHARS[::-1]
                func_print(frame.to_string(old_skool, new_skool, one_on_two=True))
