# API Reference

This documentation presents the classes and methods available for ASCII art generation using the `ascii_art_python` library.

The old system based on distinct modules (`new_skool`, `old_skool`, `full_mode`) has been replaced by a unified, simplified approach. You can now import the classes directly via:

```python
import ascii_art_python as aap

# Usage: aap.Image or aap.Video
```

Rendering modes are now selected at the time of conversion or export using the boolean parameters `old_skool` (rendering via edge detection) and `new_skool` (rendering based on background luminosity).


## 1. Class Image

Manages the conversion and manipulation of a static image into ASCII art.


### Constructors and Class Methods

- `Image(image: PIL.Image.Image, height: Optional[int] = None, width: Optional[int] = None)`

  - **Description:** Initializes an instance from a PIL/Pillow image object.

  - **Parameters:**

    - `image`: The source image (Pillow object).

    - `height`: The target height of the output image. If `None`, it is scaled proportionally or keeps the original height depending on the width parameter.

    - `width`: The target width of the output image. If `None`, it is scaled proportionally or keeps the original width depending on the height parameter.

- `Image.from_path(path: str, height: Optional[int] = None, width: Optional[int] = None) -> "Image"`

  - **Description:** Convenient class method to instantiate an image directly from a file path.

- `Image.from_string(content: str, font_size: int = 15) -> "Image"`

  - **Description:** Class method to instantiate an image directly from a character string (renders the string onto an internal canvas).

  - **Parameters:**

    - `content`: The multi-line string to convert.

    - `font_size`: The font size used for rendering the text.


### Properties

_Note:_ Method `Image.fit_terminal() -> None` automatically adjusts the size based on the device.

- `width -> int`: Retrieves or modifies the image width.

- `height -> int`: Retrieves or modifies the image height.


### Conversion and Export Methods

All generation and export methods accept the `old_skool` and `new_skool` parameters to define the visual style:

- `old_skool=True, new_skool=False`: Edges only.

- `old_skool=False, new_skool=True`: Background only (luminosity).

- `old_skool=True, new_skool=True`: Full mode (edges + background).

- `to_ndarray(old_skool: bool = True, new_skool: bool = True) -> np.typing.NDArray[np.str_]`

  - **Description:** Converts the image into a 2D NumPy array of characters representing the ASCII art.

- `to_string(old_skool: bool = True, new_skool: bool = True, one_on_two: bool = False) -> str`

  - **Description:** Returns the ASCII image as a formatted string with line breaks.

  - **Parameters:**

    - `one_on_two`: If `True`, keeps only every other line to correct the vertical stretching commonly seen in standard terminals.

- `to_image(old_skool: bool = True, new_skool: bool = True, font_size: int = 20) -> PIL.Image.Image`

  - **Description:** Generates and returns a new Pillow image where the ASCII has been drawn using a specific font size.

  - **Parameters:**

    - `font_size`: The font size to use when drawing the characters.

- `export(filename: str = "mika_export", font_size: int = 15, old_skool: bool = True, new_skool: bool = True) -> None`

  - **Description:** Exports the generated ASCII image to disk in PNG format.

  - **Parameters:**

    - `filename`: The target file name (without the `.png` extension).

    - `font_size`: The size of each character making up the image.


## 2. Class Video

Manages the conversion of a complete video into an ASCII animation. The class implements magic methods to act as an iterator (`for frame in video:`), allowing you to retrieve each frame as an `Image` object.


### Constructor

- `Video(path: str, width: Optional[int] = None, height: Optional[int] = None, wanted_fps: int = 10)`

  - **Description:** Prepares a video for ASCII processing by extracting frames via OpenCV.

  - **Parameters:**

    - `path`: Path to the source video.

    - `width`: Target width of output frames (calculated automatically if `None`).

    - `height`: Target height of output frames (calculated automatically if `None`).

    - `wanted_fps`: The desired frames per second for processing and export (default: 10).


### Properties

_Note:_ Method `Image.fit_terminal() -> None` automatically adjusts the size based on the device.

- `fps -> float`: Retrieves the effective frames per second of the ASCII video (based on the native framerate and the `wanted_fps`).

- `width -> int`: Retrieves or modifies the configured width for the ASCII video frames.

- `height -> int`: Retrieves or modifies the configured height for the ASCII video frames.


### Methods

- `export(filename: str, sound: bool = False, font_size: int = 12, old_skool: bool = True, new_skool: bool = True) -> None`

  - **Description:** Exports the processed video in `.mp4` format (mp4v codec). The export handles multiprocessing to optimize rendering speed.

  - **Parameters:**

    - `filename`: The target file name (without the `.mp4` extension).

    - `sound`: If `True`, extracts audio from the source and adds it to the final exported video.

    - `font_size`: The font size used for rendering the frames.

    - `old_skool` / `new_skool`: Defines the ASCII rendering style (see Image class).

- `print_in_terminal(old_skool: bool = True, new_skool: bool = True, func_print: Callable[[str], None] = print, auto_fit: bool = True) -> None`

  - **Description:** Plays the source video as an ASCII animation directly in the console, respecting the framerate limit. Automatically uses every other line to correct the display ratio.

  - **Parameters:**

    - `func_print`: The function used to display the strings (defaults to Python's built-in `print` function).

    - `old_skool` / `new_skool`: Defines the ASCII rendering style.

    - `auto_fit` : If True, the video will be automatically resized to fit the terminal perfectly.


### Static Methods

- `Video.transfer_audio(source_video_path: str, target_video_path: str, output_path: str) -> None`

  - **Note:** This feature is only available in Python 3.9 and later.

  - **Description:** Extracts the audio track from `source_video_path` and overlays it onto `target_video_path` (usually the silent generated ASCII video) to create a new combined video file at `output_path`.
