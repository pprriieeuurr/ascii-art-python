# Usage Examples

## Examples with CLI

### Example 1: Convert and Export an Image (Full Mode)

```bash
aap-export -w 300 -h 150 my_image.jpg image_result
```

### Example 2: Play a Video in the Terminal (Old Skool Mode)

```bash
aap-echo -m old_skool my_video.mp4
```

### Example 3: Convert a Video with Sound (New Skool Mode)

```bash
aap-export -m new_skool my_video.mp4 final_ascii_video
```

## Examples with Python

### Example 1: Convert and Export an Image (Full Mode)

```python
import ascii_art_python as aap

# Create an object from a local file using the hybrid "full_mode"
my_image = aap.full_mode.Image.from_path("my_image.jpg", width=300, height=150)

# Display ASCII in the console
print(my_image)

# Export the ASCII image as a new readable image (.png)
my_image.export("image_result")
```

### Example 2: Play a Video in the Terminal (Old Skool Mode)

```python
import ascii_art_python as aap

# Using "old_skool" for edge-detected contours
my_video = aap.old_skool.Video("my_video.mp4", width=150, fps=5)

# Play the animation live in the terminal
aap.tools.clear_terminal()
my_video.print_in_terminal(aap.tools.clean_print)
```

### Example 3: Convert a Video with Sound (New Skool Mode)

```python
import ascii_art_python as aap

# Using classic "new_skool" density
my_video = aap.new_skool.Video("my_video.mp4", fps=24)

# Export the video with sound in MP4 format (Low Quality by default)
my_video.export(
    filename="final_ascii_video", 
    export_type=aap.ascii_base.ExportType.IMAGE_FILE, 
    sound=True
)
```

### Example 4: Convert a text and print it in the Terminal (New Skool Mode)

```python
import ascii_art_python as aap

my_message = aap.new_skool.Image.from_string(
    content="Hello, World!",
    font_size=15
)

print(my_message)
```
