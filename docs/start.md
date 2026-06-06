# Getting started with Ascii Art Python.

## Installation guide

### Install ffmepef

This program requires `ffmpeg` to process videos. Before using this script, make sure to install it on your system:

- macOS:
  ```bash
  brew install ffmpeg
  ```

- Windows:
  ```powershell
  winget install ffmpeg
  # or
  choco install ffmpeg
  ```

- Linux (Debian/Ubuntu):
  ```bash
  sudo apt update && sudo apt install ffmpeg
  ```

- Linux (Fedora/Arch):
  ```bash
  sudo dnf install ffmpeg   # Fedora
  sudo pacman -S ffmpeg     # Arch Linux
  ```

### Create a virtual environment

```bash
python3 -m venv .venv
```

### Activate the virtual environment

Linux bash:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install the modules

```bash
pip install ascii-art-python
```

## Convert an image to ASCII art

```bash
aap-export ./source_image.png output_name
```
