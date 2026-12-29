"""Frame counts while a HiPERCAM FITS cube is being written."""
import numpy as np
import pytest
from astropy.io import fits

from hcam_drivers.utils import web


def write_cube(path, nframes, pixels, running=True):
    # A frame contains the image and 18 timing words. Include trailing
    # zero bytes in the last real frame, immediately before FITS padding.
    data = np.zeros((nframes, 1, pixels + 18), dtype=np.int16)
    data[:, 0, -18:-1] = -32768
    hdu = fits.PrimaryHDU(data)
    hdu.header["HIERARCH ESO DET ACQ1 WIN NX"] = pixels
    hdu.header["HIERARCH ESO DET ACQ1 WIN NY"] = 1
    hdu.writeto(str(path))
    if running:
        # Astropy writes the final count. Restore the live header in place.
        with path.open("r+b") as f:
            header = fits.Header.fromfile(f)
            header["NAXIS3"] = 0
            f.seek(0)
            f.write(header.tostring().encode("ascii"))


@pytest.fixture
def offline(monkeypatch):
    def unavailable():
        raise OSError("no frame counter")

    monkeypatch.setattr(web, "getLastFrameNumber", unavailable)


@pytest.mark.parametrize("nframes, pixels", [
    (1, 54),    # a single 144-byte frame in a 2880-byte block
    (20, 54),   # no padding
    (21, 54),   # the next block has just started
    (7, 250),   # frames straddle block boundaries
    (1, 1540),  # frame larger than a block
])
def test_count_without_frame_counter(tmp_path, offline, nframes, pixels):
    path = tmp_path / "run.fits"
    write_cube(path, nframes, pixels)
    with path.open("rb") as f:
        pipe = web.FastFITSPipe(f)
        pipe.seek_frame(nframes)
        position = f.tell()
        assert pipe.num_frames == nframes
        assert f.tell() == position
        assert len(pipe.read_frame_bytes()) == pipe.framesize


@pytest.mark.parametrize("complete", [0, 1])
def test_incomplete_frame(tmp_path, offline, complete):
    path = tmp_path / "run.fits"
    write_cube(path, 2, 54)
    with path.open("r+b") as f:
        pipe = web.FastFITSPipe(f)
        f.truncate(pipe.header_bytesize + (complete + 1) * pipe.framesize - 1)
        assert pipe.num_frames == complete


@pytest.mark.parametrize("running, expected", [(False, 2), (True, 5)])
def test_header_then_live_counter(tmp_path, monkeypatch, running, expected):
    path = tmp_path / "run.fits"
    write_cube(path, 2, 54, running)
    monkeypatch.setattr(web, "getLastFrameNumber", lambda: 5)
    with path.open("rb") as f:
        assert web.FastFITSPipe(f).num_frames == expected


def test_count_when_padding_is_replaced(tmp_path, offline):
    path = tmp_path / "run.fits"
    write_cube(path, 1, 54)
    with path.open("rb") as f:
        pipe = web.FastFITSPipe(f)
        assert pipe.num_frames == 1
        pipe.seek_frame(1)
        frame = pipe.read_frame_bytes()
        with path.open("r+b") as writer:
            writer.seek(pipe.header_bytesize + pipe.framesize)
            writer.write(frame)
        assert pipe.num_frames == 2
        assert pipe.read_frame_bytes() == frame
