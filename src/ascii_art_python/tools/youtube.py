import os
from typing import Callable, Optional
import tempfile
import yt_dlp
import shutil
from ..ascii_base import Video

__all__ = ["is_url", "min_height", "download", "export", "echo"]

def is_url(url):
    ydl_opts = {
        'simulate': True, 
        'quiet': True, 
        'no_warnings': True
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=False)
        return True
    except Exception:
        return False

def min_height(height: int) -> int:
    """
    Select the YouTube quality that most closely matches your desired setting.

    Parameters
    ----------
    height : int
        The desired height.

    Returns
    -------
    int
        The closest YouTube video quality (rounded up).
    """
    qualities = [144, 240, 360, 480, 720, 1080, 1440, 2160]
    for quality in qualities:
        if height <= quality:
            return quality
    return qualities[-1]

def download(url: str, max_height: int = 144, target_folder: str = ".", target_filename: str = "video.mp4") -> str:
    """
    Download a YouTube video

    Parameters
    ----------
    url : str
        The URL of the YouTube video.
    max_height : int
        The maximum height of the video.
    target_folder : str
        The folder to save the video.
    target_filename : str
        The name of the video file.

    Returns
    -------
    str
        The path to the downloaded video.
    """
    ydl_opts = {
        "format": f"bestvideo[height<={max_height}]+bestaudio/best[height<={max_height}]",
        "format_sort": ["codec:h264"],
        "outtmpl": os.path.join(
            target_folder,
            target_filename
        ),
        "merge_output_format": "mp4",
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return os.path.join(target_folder, target_filename)

def export(
    yt_url: str,
    export_filename: str = "youtube_video",
    height: Optional[int] = None, width: Optional[int] = None,
    new_skool: bool = True, old_skool: bool = True,
    sound: bool = True
) -> None:
    """
    Download and export a YouTube video

    Parameters
    ----------
    yt_url : str
        The URL of the YouTube video.
    export_filename : str
        The name of the exported video file.
    height : Optional[int]
        The height of the video.
    width : Optional[int]
        The width of the video.
    sound : bool
        If True, export the video with audio
    """
    with tempfile.TemporaryDirectory() as temp_folder:
        Video(
            download(yt_url, min_height(height if height is not None else 240), temp_folder),
            height = height,
            width = width
        ).export(export_filename, sound = sound)

def echo(yt_url: str, old_skool: bool = True, new_skool: bool = True, func_print: Callable[[str], None] = print):
    """
    Download and print in terminal a YouTube video.

    Parameters
    ----------
    yt_url : str
        The URL of the YouTube video.
    old_skool : bool
        If True, includes edge characters in the output.
    new_skool : bool
        If True, includes background characters in the output.
    func_print : Callable[[str], None]
        The function to use for printing.
        Default is print.
    """
    with tempfile.TemporaryDirectory() as temp_folder:
        max_width, max_height = shutil.get_terminal_size()
        max_height *= 2
        video_path =  download(yt_url, min_height(max_height), temp_folder)
        video = Video(video_path)
        video.print_in_terminal(func_print = func_print, old_skool = old_skool, new_skool = new_skool)
