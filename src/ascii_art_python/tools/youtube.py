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
    TODO
    """
    qualities = [144, 240, 360, 480, 720, 1080, 1440, 2160]
    for quality in qualities:
        if height <= quality:
            return quality
    return qualities[-1]

def download(url: str, max_width: Optional[int] = None, max_height: Optional[int] = None, target_folder: str = ".", target_filename: str = "video.mp4") -> str:
    """
    TODO
    """
    if max_height is None:
        if max_width is not None:
            max_height = max_width * (9 / 16)
        else:
            max_height = 144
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

def export(yt_url: str, export_filename: str = "youtube_video", height: int = 144, sound: bool = True): # TODO
    """
    TODO
    """
    with tempfile.TemporaryDirectory() as temp_folder:
        Video(
            download(yt_url, min_height(height), temp_folder),
            height = height
        ).export(export_filename, sound = sound)

def echo(yt_url: str, old_skool: bool = True, new_skool: bool = True, func_print: Callable[[str], None] = print):
    """
    TODO
    """
    with tempfile.TemporaryDirectory() as temp_folder:
        max_width, max_height = shutil.get_terminal_size()
        max_height *= 2
        video_path =  download(yt_url, min_height(max_height), temp_folder)
        video = Video(video_path)
        video.print_in_terminal(func_print = func_print, old_skool = old_skool, new_skool = new_skool)
