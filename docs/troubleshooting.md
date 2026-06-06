# Troubleshooting

## About ffmpeg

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

## Important Note Regarding OpenCV Dependencies

This project uses **`opencv-python-headless`** for background image processing. 

Please be aware that installing both `opencv-python` (the standard version with GUI features) and `opencv-python-headless` in the **same Python environment** will cause conflicts. Doing so may break OpenCV's display capabilities (such as `cv2.imshow()`) in your other projects.

**To avoid any issues, it is highly recommended to:**
- **Use a Virtual Environment:** Always install this project inside an isolated virtual environment (using `venv`, `conda`, or Docker).
- **Check Existing Packages:** If you are installing globally and already have `opencv-python` installed, please remove it first (`pip uninstall opencv-python`) before installing this project's requirements.
