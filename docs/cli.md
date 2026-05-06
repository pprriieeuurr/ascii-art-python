# Command-Line Interface

## 1. Create and export an image or video as ASCII art

Here is the command and its parameters:

```bash
aap-export [OPTIONS] SOURCE_PATH TARGET_FILENAME
```

Here are the options:

| Option               | Description                                                        |
|----------------------|--------------------------------------------------------------------|
| -w, --width INTEGER  | The number of characters in the width of the output.               |
| -h, --height INTEGER | The number of characters in the height of the output.              |
| -m, --mode TEXT      | full_mode / old_skool / new_skool                                  |
| --sound, --no-sound  | If the file is a video file, export it with or without audio.      |
| --help               | Show help message and exit.                                        |

## 2. Create and print an image or video as ASCII art into the terminal

Here is the command and its parameters:

```bash
aap-echo [OPTIONS] SOURCE_PATH
```

Here are the options:

| Option               | Description                                           |
|----------------------|-------------------------------------------------------|
| -w, --width INTEGER  | The number of characters in the width of the output.  |
| -h, --height INTEGER | The number of characters in the height of the output. |
| -m, --mode TEXT      | full_mode / old_skool / new_skool                     |
| --help               | Show help message and exit.                           |
