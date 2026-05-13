"""
Command-line interface module for ASCII generation.

Provides click-based commands to export or print ASCII art
from image and video files.
"""

import mimetypes
import shutil
from typing import Any, Optional, Tuple

import click

from .ascii_base import Image, Video
from .tools import clean_print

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
        The media type ('image' or 'video').

    Raises
    ------
    click.ClickException
        If the media type cannot be determined or the mode is invalid.
    """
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
@click.argument("source_path", type=click.Path(exists=True))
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
    source_path: str,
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
    click.echo(f"▶ Converting '{source_path}'...")
    click.echo(f"▶ Settings: length=({width}, {height}), mode={mode}")

    media_type = _get_media_type(source_path)
    click.echo(f"▶ Export type: {media_type}")

    if media_type == "image":
        image = Image.from_path(source_path, height=height, width=width)
        image.export(target_filename, font_size = fontsize, **MODES[mode])
        click.echo("✓ Conversion complete!")

    elif media_type == "video":
        video = Video(source_path, width=width, height=height)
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


@click.command()
@click.argument("source_path", type=click.Path(exists=True))
@click.option(
    "--mode",
    "-m",
    type=click.Choice(list(MODES.keys())),
    default="full_mode",
    help="The ASCII generation mode to use."
)
def create_and_echo(source_path: str, mode: str) -> None:
    """
    Creates and prints an ASCII art image or video in the terminal.

    Processes the input file located at SOURCE_PATH and outputs the result
    directly to the standard output.
    """
    max_width, max_height = shutil.get_terminal_size()
    max_height *= 2

    click.echo(f"▶ Converting '{source_path}'...")
    click.echo(f"▶ Settings: mode={mode}")

    media_type = _get_media_type(source_path)
    click.echo(f"▶ Echo type: {media_type}")

    if media_type == "image":
        image = Image.from_path(source_path, height=max_height)
        if image.width > max_width:
            image = Image.from_path(source_path, width=max_width)

        click.echo(image.to_string(**MODES[mode], one_on_two = True))
        click.echo("✓ Conversion complete!")

    elif media_type == "video":
        video = Video(source_path, height=max_height)
        if video.width > max_width:
            video = Video(source_path, width=max_width)

        click.clear()
        video.print_in_terminal(**MODES[mode], func_print = clean_print)
        click.echo("✓ Conversion complete!")
