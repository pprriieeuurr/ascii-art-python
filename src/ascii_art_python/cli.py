"""
Command-line interface module for ASCII generation.

Provides click-based commands to export or print ASCII art
from image and video files.
"""

import mimetypes
import shutil
from typing import Optional
import os

import click

from . import Image, Video, tools
from ._compat import YOUTUBEDL_COMPATIBILITY

MODES = {
    "full_mode": {"old_skool": True, "new_skool": True},
    "old_skool": {"old_skool": True, "new_skool": False},
    "new_skool": {"old_skool": False, "new_skool": True},
}


def _get_media_type(source_path: str) -> str:
    """
    Determines the media type of the source file.

    Parameters
    ----------
    source_path : str
        The file path to the input media.

    Returns
    -------
    str
        The type of media ("image", "video", or "youtube")

    Raises
    ------
    click.ClickException
        If the media type cannot be determined or the mode is invalid.
    """
    if not isinstance(source_path, str):
        raise click.ClickException("Error: 'source_path' must be a string.")
    if not (os.path.isfile(source_path) or (YOUTUBEDL_COMPATIBILITY and tools.youtube.is_url(source_path))):
        raise click.ClickException("Error: 'source_path' must be a valid file path or YouTube URL.")

    if YOUTUBEDL_COMPATIBILITY and tools.youtube.is_url(source_path):
        return "youtube"

    media_type, _ = mimetypes.guess_type(source_path)

    if media_type is None:
        raise click.ClickException("Error: Unable to determine the file type (image or video).")

    if media_type.startswith("image"):
        return "image"
    elif media_type.startswith("video"):
        return "video"
    else:
        raise click.ClickException(f"Error: Unsupported media type '{media_type}'.")

@click.command()
@click.argument("source_uri", type=click.STRING)
@click.argument("target_filename", type=click.STRING)
@click.option(
    "--width",
    "-w",
    type=int,
    default=None,
    help="The number of characters in the width of the output."
)
@click.option(
    "--height",
    "-h",
    type=int,
    default=None,
    help="The number of characters in the height of the output."
)
@click.option(
    "--mode",
    "-m",
    type=click.Choice(list(MODES.keys())),
    default="full_mode",
    help="The ASCII generation mode to use."
)
@click.option(
    "--fontsize",
    "-f",
    type=int,
    default=12,
    help="The size of each character in the exported video."
)
@click.option(
    "--sound/--no-sound", 
    type=bool,
    default=True,
    help="If the file is a video, export it with or without audio."
)
def create_and_export(
    source_uri: str,
    target_filename: str,
    width: Optional[int],
    height: Optional[int],
    mode: str,
    fontsize: int,
    sound: bool,
) -> None:
    """
    Creates and exports an ASCII art image or video.

    Processes the input file located at SOURCE_PATH and exports the result
    to TARGET_FILENAME with the specified settings.
    """
    click.echo(f"▶ Converting '{source_uri}'...")
    click.echo(f"▶ Settings: length=({width}, {height}), mode={mode}")

    media_type = _get_media_type(source_uri)
    click.echo(f"▶ Export type: {media_type}")

    if media_type == "image":
        image = Image.from_path(source_uri, height=height, width=width)
        image.export(target_filename, font_size = fontsize, **MODES[mode])
        click.echo("✓ Conversion complete!")

    elif media_type == "video":
        video = Video(source_uri, width=width, height=height)
        click.echo(
            f"Please note: You are about to export a video with the following settings: "
            f"length=({video.width}, {video.height}) font_size={fontsize}"
        )
        click.confirm("Do you want to continue?", abort=True)
        video.export(target_filename, sound = sound, font_size = fontsize, **MODES[mode])

        click.echo("✓ Conversion complete!")
        if sound:
            click.echo(f"✓ Your file is available here: {target_filename}_audio.mp4")
        else:
            click.echo(f"✓ Your file is available here: {target_filename}.mp4")

    elif media_type == "youtube":
        click.echo(
            f"Please note: You are about to download and export a video with the following settings: "
            
        )
        if height is not None:
            f"height={height} font_size={fontsize}"
        elif width is not None:
            f"width={width} font_size={fontsize}"
        else:
            f"height=144 font_size={fontsize}"

        click.confirm("Do you want to continue?", abort=True)
        if height is None:
            tools.youtube.export(source_uri, target_filename, sound = sound)
        else:
            tools.youtube.export(source_uri, target_filename, height, sound)
        click.echo("✓ Conversion complete!")
        if sound:
            click.echo(f"✓ Your file is available here: {target_filename}_audio.mp4")
        else:
            click.echo(f"✓ Your file is available here: {target_filename}.mp4")


@click.command()
@click.argument("source_uri", type=click.STRING)
@click.option(
    "--mode",
    "-m",
    type=click.Choice(list(MODES.keys())),
    default="full_mode",
    help="The ASCII generation mode to use."
)
def create_and_echo(source_uri: str, mode: str) -> None:
    """
    Creates and prints an ASCII art image or video in the terminal.

    Processes the input file located at SOURCE_PATH and outputs the result
    directly to the standard output.
    """

    click.echo(f"▶ Converting '{source_uri}'...")
    click.echo(f"▶ Settings: mode={mode}")

    media_type = _get_media_type(source_uri)
    click.echo(f"▶ Echo type: {media_type}")

    if media_type == "image":
        image = Image.from_path(source_uri)

        click.echo(image.to_string(**MODES[mode], one_on_two = True))
        click.echo("✓ Conversion complete!")

    elif media_type == "video":
        video = Video(source_uri, wanted_fps = 10)

        click.clear()
        video.print_in_terminal(**MODES[mode], func_print = tools.terminal.clean_print)
        click.echo("✓ Conversion complete!")

    elif media_type == "youtube":
        click.clear()
        tools.youtube.echo(source_uri, **MODES[mode], func_print = tools.terminal.clean_print)
        click.echo("✓ Conversion complete!")
