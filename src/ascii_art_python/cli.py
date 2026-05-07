import mimetypes
import shutil
import sys
import click
from . import full_mode, old_skool, new_skool

from .tools import clean_print

MODES = {
    "full_mode": full_mode,
    "old_skool": old_skool,
    "new_skool": new_skool
}

@click.command()
@click.argument("source_path", type=click.Path(exists=True))
@click.argument("target_filename", type=click.STRING)
@click.option("--width", "-w", type=int, default=None, help="The number of characters in the width of the output")
@click.option("--height", "-h", type=int, default=None, help="The number of characters in the height of the output")
@click.option("--mode", "-m", type=click.Choice(["full_mode", "old_skool", "new_skool"]), default="full_mode", help="full_mode / old_skool / new_skool")
@click.option("--sound/--no-sound", type=bool, default=True, help="If the file is a video file, export it with or without audio.")
def create_and_export(source_path, target_filename, width, height, mode, sound):
    """
    Creates and exports an ASCII art image or video.
    """
    click.echo(f"▶ Converting '{source_path}'...")
    click.echo(f"▶ Settings: length=({width}, {height}), mode={mode}")

    type_mime, _ = mimetypes.guess_type(source_path)

    if type_mime is None:
        click.secho("✗ Error: Unable to determine which export type to use")
        sys.exit(1)
    elif type_mime.startswith('image'):
        click.echo("▶ Export type: image")
        if mode not in MODES:
            click.secho(f"✗ Error: Mode '{mode}' is not recognized.")
            sys.exit(1)

        module = MODES[mode]
        image = module.Image.from_path(source_path, width, height)
        image.export(target_filename)
        click.echo("✓ Conversion complete!")
    elif type_mime.startswith('video'):
        click.echo("▶ Export type: video")
        if mode not in MODES:
            click.secho(f"✗ Error: Mode '{mode}' is not recognized.")
            sys.exit(1)

        module = MODES[mode]
        video = module.Video(source_path, width, height)
        click.echo(f"Please note: You are about to export a video with the following settings: length=({video.width}, {video.height})")
        click.confirm("Do you want to continue?", abort=True)
        video.export(target_filename, sound=sound)
        click.echo("✓ Conversion complete!")
        if sound:
            click.echo(f"✓ Your file is available here: {target_filename}_audio.mp4")
        else:
            click.echo(f"✓ Your file is available here: {target_filename}.mp4")
    else:
        click.secho("✗ Error: Unable to determine which export type to use")
        sys.exit(1)


@click.command()
@click.argument("source_path", type=click.Path(exists=True))
@click.option("--mode", "-m", default="full_mode", help="full_mode / old_skool / new_skool")
def create_and_echo(source_path, mode):
    """
    Creates and prints an ASCII art image or video.
    """
    max_width, max_height = shutil.get_terminal_size()
    max_height *= 2
    click.echo(f"▶ Converting '{source_path}'...")
    click.echo(f"▶ Settings: mode={mode}")

    type_mime, _ = mimetypes.guess_type(source_path)

    if type_mime is None:
        click.secho("✗ Error: Unable to determine which export type to use")
        sys.exit(1)
    elif type_mime.startswith('image'):
        click.echo("▶ Echo type: image")
        if mode not in MODES:
            click.secho(f"✗ Error: Mode '{mode}' is not recognized.")
            sys.exit(1)

        module = MODES[mode]
        image = module.Image.from_path(source_path, width, height)
        click.echo(image.get_alternate_lines())
        click.echo("✓ Conversion complete!")
    elif type_mime.startswith('video'):
        click.echo("▶ Echo type: video")
        if mode not in MODES:
            click.secho(f"✗ Error: Mode '{mode}' is not recognized.")
            sys.exit(1)

        module = MODES[mode]
        video = module.Video(source_path, height = max_height)
        if video.width > max_width:
            video = module.Video(source_path, width = max_width)
        click.clear()
        video.print_in_terminal(clean_print)
        click.echo("✓ Conversion complete!")
    else:
        click.secho("✗ Error: Unable to determine which export type to use")
        sys.exit(1)
