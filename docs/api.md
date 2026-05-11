# API Reference

This documentation presents the classes and methods available for ASCII art generation. The API is divided into a base module (`ascii_base`) and three main usage modules that determine the rendering style:

- `new_skool`: Uses only background characters based on luminosity.
- `old_skool`: Uses only directional characters based on edge detection.
- `full_mode`: Combines background characters and edges for detailed rendering.

## 1. Class Image

Manages the conversion and manipulation of a static image into ASCII art. This class is accessible via the `new_skool`, `old_skool`, and `full_mode` modules.

### Constructors and Class Methods

- `Image(image: PIL.Image.Image, height: Optional[int] = None, width: Optional[int] = None)`
    - **Description:** Initializes an instance from an image object of the PIL/Pillow library.
    - **Parameters:**
        - `image`: The source image (Pillow object).
        - `height`: The target height of the output image. If None, it is scaled proportionally or keeps the original height depending on the width parameter.
        - `width`: The target width of the output image. If None, it is scaled proportionally or keeps the original width depending on the height parameter.
- `Image.from_path(path: str, height: Optional[int] = None, width: Optional[int] = None) -> Image`
    - **Description:** Convenient class method to instantiate an image directly from a file path.
- `Image.from_string(content: str, font_size: int = 15) -> Image`
    - **Description:** Class method to instantiate an image directly from a character string (renders the string onto an internal canvas).
    - **Parameters:**
        - `content`: The multi-line string to convert.
        - `font_size`: The font size used for rendering the text.

### Properties

- `width -> int`: Retrieves or modifies the image width.
- `height -> int`: Retrieves or modifies the image height.

### Methods

- `get_backgrounds(bg_chars: Optional[List[str]] = None, better_contrast: bool = True) -> List[str]`
    - **Description:** Calculates the background ASCII characters based on image luminosity.
    - **Parameters:**
        - `bg_chars` is a list of characters ordered by visual density (uses a default list if None).
        - `better_contrast` If this is `True`, the program will automatically increase the contrast to improve the final result.
- `get_edges(edge_chars: Optional[List[str]] = None) -> List[str]`
    - **Description:** Detects image edges and maps them to directional ASCII characters.
    - **Parameters:** 
        - `edge_chars` is a list of exactly 4 characters representing edges (vertical, diagonal-up, horizontal, diagonal-down).
        - `color_edges` If True, performs edge detection on LAB color channels to catch isoluminant edges (better quality but slower). If False, uses grayscale edge detection (faster, recommended for videos).
- `to_list(**kwargs: Any) -> List[str]`
    - **Parameters:** The parameters depend on the module being used. They allow you to add functionality to the function.
    - **Description:** Converts the image into a list of strings (one string per line). Its behavior depends on the module used (`new_skool`, `old_skool`, `full_mode`).
- `to_image(font_size: int = 20) -> PIL.Image.Image`
    - **Description:** Generates and returns a new Pillow image where the ASCII has been drawn using a specific font size.
- `get_alternate_lines() -> str`
    - **Description:** Retrieves every other line of the generated ASCII text. Useful for correcting vertical stretching in standard terminals.
- `export(filename: str = "mika_export", font_size: int = 15) -> None`
    - **Description:** Exports the generated ASCII image to disk in PNG format.
    - **Parameters:**
      - `filename` is the target file name (without the `.png` extension).
      - `font_size` is the size of each character that makes up the image.

## 2. Class Video

Manages the conversion of a complete video into an ASCII animation. Available in `new_skool`, `old_skool`, and `full_mode`.

### Constructor

_(Note: The signature below is the one exposed by the new_skool, old_skool and full_mode modules)_

- `Video(path: str, width: Optional[int] = None, height: Optional[int] = None, fps: int = 10)`
    - **Description:** Prepares a video for ASCII processing using the image mode corresponding to the called module.
    - **Parameters:**
        - `path`: Path to the source video.
        - `width`: Target width of output frames (calculated automatically if `None`).
        `height`: Target height of output frames (calculated automatically if `None`).
        - `fps`: Maximum frames per second for processing and export (default: 10).

### Properties

- `fps -> float`: Retrieves the native FPS of the source video.
- `original_size -> Tuple[int, int]`: Retrieves the original dimensions of the video.
- `width -> int`: Retrieves or modifies the configured width for the ASCII video.
- `height -> int`: Retrieves or modifies the configured height for the ASCII video.

### Methods

- `export(filename: str = "mika_export", sound: bool = False) -> None`
    - **Description:** Exports the processed video in `.mp4` format (mp4v codec).
    - **Parameters:**
        - `filename`: The target file name (without extension).
        - `sound`: If `True`, extracts audio from the source and adds it to the final exported video.
- `print_in_terminal(func_print: Callable[[str], None] = print) -> None`
    - **Description:** Plays the source video as an ASCII animation directly in the console, respecting the framerate limit (fps). Uses `get_alternate_lines()` to correct the display ratio.
    - **Parameters:** `func_print` is the function used to display the strings (the native Python print function by default).

### Static Methods

- `Video.transfer_audio(source_video_path: str, target_video_path: str, output_path: str) -> None`
- **Description:** Extracts the audio track from `source_video_path` and applies it to `target_video_path` to generate a new video file `output_path`.
