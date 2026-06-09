from ascii_art_python.ascii_base import Image, Video
import pytest
import PIL.Image
import PIL.ImageFont
import numpy as np
import cv2



@pytest.fixture
def real_fake_video(tmp_path):
    video_path = str(tmp_path / "dummy_video.mp4")
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(video_path, fourcc, 10.0, (100, 100))
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    for _ in range(10):
        out.write(frame)
    out.release()
    return video_path

@pytest.fixture
def real_fake_image(tmp_path):
    image_path = str(tmp_path / "dummy_image.png")
    image = PIL.Image.new("RGB", (100, 50))
    image.save(image_path)
    image.close()
    return image_path



class TestImage:
    class TestDefaultConstructor:
        def test_invalid_user_inputs(self):
            with pytest.raises(TypeError):
                Image(image = "This is not an image.")


    class TestOthersConstructor:
        def test_from_string_returns_image(self):
            image = Image.from_string("Hello, world")
            assert isinstance(image, Image)

        def test_from_string_returns_size(self):
            image = Image.from_string("Hello, world!", font_size = 12)
            font = PIL.ImageFont.truetype(Image.MONOSPACE_FONT, 12)
            assert image.width == int(font.getlength("Hello, world!"))
            assert image.height == 12

        def test_from_string_errors(self):
            with pytest.raises(TypeError):
                Image.from_string(42)
            with pytest.raises(TypeError):
                Image.from_string("Hello, World!", "This is not an int")
            with pytest.raises(ValueError):
                Image.from_string("Hello, World!", -9)

        def test_from_path_returns_image(self, real_fake_image):
            image_ascii = Image.from_path(real_fake_image)
            assert isinstance(image_ascii, Image)

        def test_from_path_errors(self, tmp_path):
            with pytest.raises(TypeError):
                Image.from_path(42)
            with pytest.raises(FileNotFoundError):
                Image.from_path(str(tmp_path / "file_name.png"))


    class TestSize:
        def test_image_initialization_success(self):
            fake_image = PIL.Image.new("RGB", (100, 50))
            image = Image(image = fake_image)
            assert image.width == 100
            assert image.height == 50

        @pytest.mark.parametrize("invalid_width, expected_error", [
            ("100", TypeError),
            (50.5, TypeError),
            (-10, ValueError)
        ])
        def test_image_width_setter_errors(self, invalid_width, expected_error):
            with pytest.raises(expected_error):
                image = Image(PIL.Image.new("RGB", (100, 50)))
                image.width = invalid_width

        @pytest.mark.parametrize("invalid_height, expected_error", [
            ("100", TypeError),
            (50.5, TypeError),
            (-10, ValueError)
        ])
        def test_image_height_setter_errors(self, invalid_height, expected_error):
            with pytest.raises(expected_error):
                image = Image(PIL.Image.new("RGB", (100, 50)))
                image.height = invalid_height

        def test_auto_resize_width(self):
            fake_image = PIL.Image.new("RGB", (100, 50))
            image = Image(image = fake_image, height = 25)
            assert image.width == 50
            assert image.height == 25

        def test_auto_resize_height(self):
            fake_image = PIL.Image.new("RGB", (100, 50))
            image = Image(image = fake_image, width = 50)
            assert image.width == 50
            assert image.height == 25


    class TestTreatment:
        def test_to_string_line_count(self):
            image = Image(PIL.Image.new("RGB", (100, 50)))
            string_image = image.to_string(one_on_two = True).split("\n")
            assert len(string_image) == 25
            assert all([len(line) == 100 for line in string_image])
            assert string_image == str(image).split("\n")

        def test_white_background_values(self):
            image = Image(PIL.Image.new("RGB", (100, 50), color = (255, 255, 255)))
            assert image._get_background_values(12, better_contrast = False).tolist() == [[11] * 100] * 50

        def test_gradient_background_values(self):
            image = PIL.Image.new("RGB", (255, 1))
            for i in range(1, 256):
                image.putpixel((i - 1, 0), (i, i, i))
            image_ascii = Image(image)
            values: list = image_ascii._get_background_values(5, better_contrast = False).tolist()
            assert all(values[0].count(i) == 51 for i in range(5)), [values[0].count(i) for i in range(5)]

        def test_invalid_mode(self):
            fake_image = PIL.Image.new("RGB", (100, 50))
            image = Image(image = fake_image)
            with pytest.raises(TypeError):
                image.to_ndarray(old_skool = "not a bool")
            with pytest.raises(TypeError):
                image.to_ndarray(new_skool = "not a bool")

        @pytest.mark.parametrize("invalid_fontsize, expected_error", [
            ("100", TypeError),
            (50.5, TypeError),
            (-10, ValueError)
        ])
        def test_to_image_invalid_fontsize(self, invalid_fontsize, expected_error):
            fake_image = PIL.Image.new("RGB", (100, 50))
            with pytest.raises(expected_error):
                image = Image(image = fake_image).to_image(font_size = invalid_fontsize)

        def test_to_image_line_count(self):
            fake_image = PIL.Image.new("RGB", (100, 50))
            image = Image(image = fake_image).to_image(font_size = 15)
            assert isinstance(image, PIL.Image.Image)
            assert image.size == (1500, 750)


    class TestExport:
        def test_export_file_exists(self, tmp_path):
            file_path = tmp_path / "file_name.png"
            file_path.touch()
            with pytest.raises(TypeError):
                image = Image(PIL.Image.new("RGB", (100, 50)))
                image.export(4)
            with pytest.raises(FileExistsError):
                image = Image(PIL.Image.new("RGB", (100, 50)))
                image.export(str(file_path)[:-4])

        def test_export_success(self, tmp_path):
            file_path = tmp_path / "file_name.png"
            image = Image(PIL.Image.new("RGB", (100, 50)))
            image.export(str(file_path)[:-4])
            assert file_path.exists()



class TestVideo:
    class TestDefaultConstructor:
        def test_invalid_user_inputs(self, real_fake_video, tmp_path):
            video_path = tmp_path / "video.mp4"
            with pytest.raises(FileNotFoundError):
                Video(path = str(video_path))
            video_path.touch()
            with pytest.raises(ValueError):
                Video(path = str(video_path))
            video_path = real_fake_video
            with pytest.raises(TypeError):
                Video(path = 42)
            with pytest.raises(TypeError):
                Video(path = video_path, width = "This is not an int")
            with pytest.raises(TypeError):
                Video(path = video_path, height = "This is not an int")
            with pytest.raises(TypeError):
                Video(path = video_path, wanted_fps = "This is not an int")
            with pytest.raises(ValueError):
                Video(path = video_path, wanted_fps = -8)


    class TestVideoSize:
        def test_video_auto_size(self, real_fake_video):
            video_path = real_fake_video
            video = Video(path = str(video_path))
            assert video.width == 100
            assert video.height == 100

        def test_video_auto_width(self, real_fake_video):
            video = Video(path = str(real_fake_video), height = 50)
            assert video.width == 50
            assert video.height == 50

        def test_video_lenght(self, real_fake_video):
            video = Video(path = str(real_fake_video), wanted_fps = 5)
            assert len(video) == 5


    class TestTreatment:
        def test_images(self, real_fake_video):
            video = Video(path = str(real_fake_video), height = 10, wanted_fps = 5)
            for image in video:
                assert isinstance(image, Image)
                assert image.height == 10


    class TestExport:
        def test_export_success(self, tmp_path, real_fake_video):
            file_path = tmp_path / "file_name.mp4"
            video = Video(path = str(real_fake_video))
            video.export(str(file_path)[:-4])
            assert file_path.exists()

        def test_export_file_exists(self, tmp_path, real_fake_video):
            file_path = tmp_path / "file_name.mp4"
            file_path.touch()
            with pytest.raises(FileExistsError):
                video = Video(path = real_fake_video)
                video.export(filename = str(file_path)[:-4])

        def test_export_errors(self, tmp_path, real_fake_video):
            file_name = str(tmp_path / "mika_export")
            path = str(real_fake_video)
            with pytest.raises(TypeError):
                Video(path = path).export(filename = 42)
            with pytest.raises(TypeError):
                Video(path = path).export(filename = file_name, sound = 42)
            with pytest.raises(TypeError):
                Video(path = path).export(filename = file_name, font_size = "42")
            with pytest.raises(ValueError):
                Video(path = path).export(filename = file_name, font_size = -3)
