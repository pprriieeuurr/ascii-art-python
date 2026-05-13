"""
Unit test suite for the ASCII art generator.
Run with the command: pytest test_ascii_api.py
"""

from unittest.mock import MagicMock, patch

import numpy as np
import PIL.Image
import pytest

from ascii_art_python import ascii_base

# --- FIXTURES ---


@pytest.fixture
def two_color_image():
    """
    Creates a simple 20x20 pixel PIL image (half black, half white)
    ideal for testing edge detection and background colors.
    """
    array = np.zeros((20, 20, 3), dtype=np.uint8)
    array[10:, :] = 255
    return PIL.Image.fromarray(array)


@pytest.fixture
def mock_cv2_videocapture():
    """
    Mocks cv2.VideoCapture to test the Video class without needing a real MP4 file.
    """
    with patch("cv2.VideoCapture") as mock_cap_class:
        mock_instance = MagicMock()
        mock_instance.isOpened.return_value = True

        def mock_get(prop_id):
            if prop_id == 5:
                return 24.0
            elif prop_id == 7:
                return 10.0
            return 0.0

        mock_instance.get.side_effect = mock_get

        fake_frame = np.zeros((50, 50, 3), dtype=np.uint8)
        mock_instance.read.return_value = (True, fake_frame)

        mock_cap_class.return_value = mock_instance
        yield mock_cap_class


# --- TESTS FOR THE IMAGE CLASS (Base and Properties) ---


class TestImageBase:
    def test_valid_initialization(self, two_color_image):
        """Tests proper initialization with a PIL image."""
        img = ascii_base.Image(two_color_image)
        assert img.width == 20
        assert img.height == 20

    def test_invalid_initialization(self):
        """Tests the rejection of a non-PIL type."""
        with pytest.raises(TypeError, match="image must be a PIL.Image.Image object"):
            ascii_base.Image("This is not an image")

    def test_proportional_resizing(self, two_color_image):
        """Tests automatic height/width calculation."""
        img_fixed_width = ascii_base.Image(two_color_image, width=10)
        assert img_fixed_width.width == 10
        assert img_fixed_width.height == 10

        img_fixed_height = ascii_base.Image(two_color_image, height=5)
        assert img_fixed_height.width == 5
        assert img_fixed_height.height == 5

    def test_property_setters(self, two_color_image):
        """Tests width and height property validation."""
        img = ascii_base.Image(two_color_image)

        with pytest.raises(TypeError):
            img.width = "ten"
        with pytest.raises(ValueError):
            img.height = -5

    def test_to_ndarray_invalid_args(self, two_color_image):
        """Tests the validation of boolean arguments for rendering modes."""
        img = ascii_base.Image(two_color_image)
        with pytest.raises(TypeError, match="old_skool must be a bool"):
            img.to_ndarray(old_skool="yes")
        with pytest.raises(TypeError, match="new_skool must be a bool"):
            img.to_ndarray(new_skool=123)

    def test_from_string(self):
        """Tests generation from a string."""
        text = "Hello\nWorld"
        img = ascii_base.Image.from_string(text, font_size=10)
        assert img.height == 20
        assert isinstance(img, ascii_base.Image)


# --- TESTS FOR DIFFERENT MODES (via parameters) ---


class TestModes:
    def test_new_skool_mode(self, two_color_image):
        """new_skool mode should return background characters ndarray."""
        img = ascii_base.Image(two_color_image, width=10, height=10)
        ascii_arr = img.to_ndarray(old_skool=False, new_skool=True)
        assert ascii_arr.shape == (10, 10)
        assert isinstance(ascii_arr[0, 0], np.str_)

    def test_old_skool_mode(self, two_color_image):
        """old_skool mode should return edge characters ndarray."""
        img = ascii_base.Image(two_color_image, width=10, height=10)
        ascii_arr = img.to_ndarray(old_skool=True, new_skool=False)
        assert ascii_arr.shape == (10, 10)

    def test_full_mode(self, two_color_image):
        """full_mode (both flags True) should generate a combined ndarray."""
        img = ascii_base.Image(two_color_image, width=10, height=10)
        ascii_arr = img.to_ndarray(old_skool=True, new_skool=True)
        assert ascii_arr.shape == (10, 10)


# --- TESTS FOR THE VIDEO CLASS ---


class TestVideoBase:
    @patch("pathlib.Path.is_file", return_value=True)
    def test_video_initialization(self, mock_is_file, mock_cv2_videocapture):
        """Tests initialization of a video with OpenCV mocks."""
        vid = ascii_base.Video("fake_video.mp4", wanted_fps=12)

        assert vid.path == "fake_video.mp4"
        assert vid.wanted_fps == 12
        assert vid.fps == 12.0
        assert vid.height * vid.width == 2500

    @patch("pathlib.Path.is_file", return_value=False)
    def test_video_initialization_file_not_found(self, mock_is_file):
        """Tests that an error is raised if the video file does not exist."""
        with pytest.raises(ValueError, match="path must be a valid file path"):
            ascii_base.Video("nonexistent_video.mp4")

    @patch("pathlib.Path.is_file", return_value=True)
    def test_video_iteration(self, mock_is_file, mock_cv2_videocapture):
        """Tests iterating through the video frames."""
        vid = ascii_base.Video("fake_video.mp4", wanted_fps=24)

        mock_instance = mock_cv2_videocapture.return_value
        fake_frame = np.zeros((50, 50, 3), dtype=np.uint8)
        mock_instance.read.side_effect = [
            (True, fake_frame),
            (True, fake_frame),
            (False, None),
        ]

        frames = list(vid)

        assert len(frames) == 2
        assert isinstance(frames[0], ascii_base.Image)

    @patch("pathlib.Path.is_file")
    @patch.object(ascii_base, "VideoFileClip")
    def test_transfer_audio(self, mock_videofileclip, mock_is_file):
        """Tests the audio transfer logic (mocked)."""
        mock_is_file.side_effect = lambda path: path.name != "output.mp4"

        mock_source = MagicMock()
        mock_target = MagicMock()
        mock_final = MagicMock()

        mock_source.__enter__.return_value = mock_source
        mock_target.__enter__.return_value = mock_target

        mock_videofileclip.side_effect = [mock_source, mock_target]
        mock_target.with_audio.return_value = mock_final

        ascii_base.Video.transfer_audio("source.mp4", "target.mp4", "output.mp4")

        mock_target.with_audio.assert_called_once_with(mock_source.audio)
        mock_final.write_videofile.assert_called_once()
        mock_source.__exit__.assert_called_once()
        mock_target.__exit__.assert_called_once()
        mock_final.close.assert_called_once()
