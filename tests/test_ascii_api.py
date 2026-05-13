"""
Unit test suite for the ASCII art generator.
Run with the command: pytest test_ascii_art.py
"""

import pytest
import numpy as np
import PIL.Image
from unittest.mock import patch, MagicMock

# Project modules import
from ascii_art_python import (
    ascii_base,
    new_skool,
    old_skool,
    full_mode
)


# --- FIXTURES ---

@pytest.fixture
def two_color_image():
    """
    Creates a simple 20x20 pixel PIL image (half black, half white)
    ideal for testing edge detection and background colors.
    """
    array = np.zeros((20, 20, 3), dtype=np.uint8)
    array[10:, :] = 255  # The lower half becomes white
    return PIL.Image.fromarray(array)


@pytest.fixture
def mock_cv2_videocapture():
    """
    Mocks cv2.VideoCapture to test the Video class without needing a real MP4 file.
    """
    with patch('cv2.VideoCapture') as mock_cap_class:
        mock_instance = MagicMock()
        mock_instance.isOpened.return_value = True
        
        # Mock get() for FPS and FRAME_COUNT
        def mock_get(prop_id):
            if prop_id == 5: # cv2.CAP_PROP_FPS
                return 24.0
            elif prop_id == 7: # cv2.CAP_PROP_FRAME_COUNT
                return 10.0
            return 0.0
        mock_instance.get.side_effect = mock_get
        
        # Mock read() to return a fake frame
        fake_frame = np.zeros((50, 50, 3), dtype=np.uint8)
        mock_instance.read.return_value = (True, fake_frame)
        
        mock_cap_class.return_value = mock_instance
        yield mock_cap_class


# --- TESTS FOR THE IMAGE CLASS (Base and Properties) ---

class TestImageBase:
    
    def test_valid_initialization(self, two_color_image):
        """Tests proper initialization with a PIL image."""
        # We use full_mode.Image because ascii_base.Image is abstract
        img = full_mode.Image(two_color_image)
        assert img.width == 20
        assert img.height == 20

    def test_invalid_initialization(self):
        """Tests the rejection of a non-PIL type."""
        with pytest.raises(TypeError, match="image must be a PIL.Image.Image object"):
            full_mode.Image("This is not an image")

    def test_proportional_resizing(self, two_color_image):
        """Tests automatic height/width calculation."""
        img_fixed_width = full_mode.Image(two_color_image, width=10)
        assert img_fixed_width.width == 10
        assert img_fixed_width.height == 10

        img_fixed_height = full_mode.Image(two_color_image, height=5)
        assert img_fixed_height.width == 5
        assert img_fixed_height.height == 5

    def test_property_setters(self, two_color_image):
        """Tests width and height property validation."""
        img = full_mode.Image(two_color_image)
        
        with pytest.raises(TypeError):
            img.width = "ten"
        with pytest.raises(ValueError):
            img.height = -5

    def test_get_backgrounds(self, two_color_image):
        """Tests the generation of background characters."""
        img = full_mode.Image(two_color_image, width=10, height=10)
        backgrounds = img.get_backgrounds()
        
        assert len(backgrounds) == 10
        assert len(backgrounds[0]) == 10
        assert isinstance(backgrounds[0], str)

    def test_invalid_get_backgrounds(self, two_color_image):
        """Tests validation of custom arguments for bg_chars."""
        img = full_mode.Image(two_color_image)
        with pytest.raises(TypeError):
            img.get_backgrounds(bg_chars="string_instead_of_list")
        with pytest.raises(ValueError):
            img.get_backgrounds(bg_chars=["a", "bb", "c"]) # "bb" is too long

    def test_get_edges(self, two_color_image):
        """Tests the detection and generation of ASCII edges."""
        img = full_mode.Image(two_color_image, width=10, height=10)
        edges = img.get_edges()
        
        assert len(edges) == 10
        assert len(edges[0]) == 10
        assert isinstance(edges[0], str)

    def test_invalid_get_edges(self, two_color_image):
        """Tests validation of arguments for edge_chars."""
        img = full_mode.Image(two_color_image)
        with pytest.raises(ValueError, match="edge_chars must be a list of 4 characters"):
            img.get_edges(edge_chars=["|", "-", "/"]) # Only 3 characters

    def test_from_string(self):
        """Tests generation from a string."""
        text = "Hello\nWorld"
        img = full_mode.Image.from_string(text, font_size=10)
        assert img.height == 20 # 2 lines * font size 10
        assert isinstance(img, full_mode.Image)


# --- TESTS FOR DIFFERENT MODES ---

class TestModes:

    def test_new_skool_mode(self, two_color_image):
        """new_skool should only return background characters."""
        img = new_skool.Image(two_color_image, width=5, height=5)
        ascii_list = img.to_list()
        assert ascii_list == img.get_backgrounds()

    def test_old_skool_mode(self, two_color_image):
        """old_skool should only return edge characters."""
        img = old_skool.Image(two_color_image, width=5, height=5)
        ascii_list = img.to_list()
        assert ascii_list == img.get_edges()

    def test_full_mode(self, two_color_image):
        """full_mode should be a combination."""
        img = full_mode.Image(two_color_image, width=5, height=5)
        ascii_list = img.to_list()
        # We simply check that a list is properly generated
        assert len(ascii_list) == 5
        assert len(ascii_list[0]) == 5


# --- TESTS FOR THE VIDEO CLASS ---

class TestVideoBase:

    @patch('pathlib.Path.is_file', return_value=True)
    def test_video_initialization(self, mock_is_file, mock_cv2_videocapture):
        """Tests initialization of a video with OpenCV mocks."""
        vid = full_mode.Video("fake_video.mp4", fps=12)
        
        assert vid.path == "fake_video.mp4"
        assert vid.wanted_fps == 12
        assert vid.fps == 24.0 # Mocked value returned by cv2.CAP_PROP_FPS
        assert vid.height * vid.width == 2500

    @patch('pathlib.Path.is_file', return_value=False)
    def test_video_initialization_file_not_found(self, mock_is_file):
        """Tests that an error is raised if the video file does not exist."""
        with pytest.raises(ValueError, match="path must be a valid file path"):
            full_mode.Video("nonexistent_video.mp4")

    @patch('pathlib.Path.is_file', return_value=True)
    def test_video_iteration(self, mock_is_file, mock_cv2_videocapture):
        """Tests iterating through the video frames."""
        vid = full_mode.Video("fake_video.mp4", fps=24)
        
        # Limit the mock to simulate the end of the video after 2 frames
        mock_instance = mock_cv2_videocapture.return_value
        fake_frame = np.zeros((50, 50, 3), dtype=np.uint8)
        mock_instance.read.side_effect = [(True, fake_frame), (True, fake_frame), (False, None)]
        
        frames = list(vid) # Consumes the iterator
        
        assert len(frames) == 2
        assert isinstance(frames[0], full_mode.Image)

    @patch('pathlib.Path.is_file')
    @patch.object(ascii_base, 'VideoFileClip')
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
