# Comprehensive Usage Examples

This document provides comprehensive examples of how to use the `ascii_art_python` library. It covers both the Command Line Interface (CLI) for quick, standalone operations, and the Python API for programmatic integration.


## 1. Command Line Interface (CLI)

The CLI is the easiest way to quickly convert your media directly from your terminal.

The available modes for the `--mode` (or `-m`) argument are:

- `full_mode`: Full mode (edges + background) - _Default mode_

- `old_skool`: Edges only (edge detection)

- `new_skool`: Background only (luminosity)


### 1.1. Direct display in the terminal (`aap-echo`)

This command allows you to play an image or video directly in your console. The tool automatically resizes the rendering to fit the current size of your terminal.


#### Display a simple image

The image will be displayed using the full mode by default.

```bash
aap-echo my_image.jpg
```


#### Play a video with the "Matrix" style (edges only)

The `-m` (or `--mode`) option forces the `old_skool` style.

```bash
aap-echo "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -m old_skool
```


### 1.2. Exporting to a file (`aap-export`)

This command converts your media and saves them to disk (as `.png` for images, and `.mp4` for videos). You must specify the source path and the destination file name (without the extension).


#### Export an image with a specific width

Here, we export a photo by limiting the width to 150 characters and using only the background luminosity (`new_skool`). The tool will generate a `landscape_ascii.png` file.

```bash
aap-export landscape.jpg landscape_ascii -w 150 -m new_skool
```


#### Export a complete video with original sound

This example exports a video, reduces the font size for more details (`-f 10`), and ensures the sound is preserved. The final file will be named `ascii_clip_audio.mp4`.

```bash
aap-export music_video.mp4 ascii_clip --sound -f 10
```


#### Export a video without sound (muted)

If you want to export a video without including the original audio track, you can use the `--no-sound` flag.

```bash
aap-export my_video.mp4 muted_video --no-sound -m full_mode
```


## 2. Python API Usage

If you are building your own scripts or applications, you can use the Python API. The unified structure allows you to load media and select your rendering styles programmatically.

```python
import ascii_art_python as aap
```


### 2.1. Convert and display an image in the console

This example shows how to load an image from the disk and display it directly in the terminal. Using `one_on_two=True` prevents the image from appearing too vertically stretched (a common behavior in terminals).

```python
import ascii_art_python as aap

# Load the image by setting a target width (height will be calculated automatically)
img = aap.Image.from_path("my_image.jpg", width=100)

# Display the image in the console with full mode (edges + background)
print(img.to_string(old_skool=True, new_skool=True, one_on_two=True))
```


### 2.2. Export an image to PNG with different styles

Here, we will generate a real image (PNG) from a photo, but using only the "Old Skool" style (edge detection).

```python
import ascii_art_python as aap

img = aap.Image.from_path("landscape.jpg", width=150)

# Export with edges only (without the textured background)
img.export(
    filename="landscape_edges",
    font_size=15,
    old_skool=True, 
    new_skool=False
)

# Export with background only (without edges)
img.export(
    filename="landscape_luminosity",
    font_size=15,
    old_skool=False, 
    new_skool=True
)
```


### 2.3. Generate ASCII art from text

You can use `from_string` to transform text into an image that will then be processed like any other source image.

```python
import ascii_art_python as aap

my_text = """Hello
world!
This is a test."""

# Create an ASCII image from the string
img_text = aap.Image.from_string(my_text, font_size=20)

# Direct display
print(img_text)
# (Calling print() automatically uses the magic method __str__ 
# which is a shortcut for to_string(one_on_two=True))
```


### 2.4. Play an ASCII video in the terminal

For a "Matrix" effect, you can play a video directly in your command prompt.

```python
import ascii_art_python as aap

# Video preparation (width of 80 characters, 15 frames per second)
video = aap.Video("my_video.mp4", width=80, wanted_fps=15)

# Playback in the terminal in full mode
print("Starting playback...")
video.print_in_terminal(old_skool=True, new_skool=True)
```


### 2.5. Export a complete video with sound

This example takes a source video, transforms it into ASCII art (full mode) and transfers the original audio track to the final file. This is the heaviest operation, it uses multiprocessing internally.

```python
import ascii_art_python as aap

# Loading the video with a moderate resolution to limit computation time
video = aap.Video("music_video.mp4", width=120, wanted_fps=24)

# Export in MP4 format
video.export(
    filename="ascii_clip", 
    sound=True,           # Keep the original audio
    font_size=12,         # Font size for the final rendering
    old_skool=True, 
    new_skool=True
)
```
