from __future__ import annotations

import logging
import random
import unittest
from io import BytesIO
from pathlib import Path

from hvdaccelerators import vpdq
from PIL import Image

log = logging.getLogger(__name__)
log.setLevel(logging.WARNING)
logging.basicConfig()


def load_test_image() -> Image.Image:
    with Image.open(Path(__file__).parent / "test.png") as im:
        im = im.convert("RGB")
    im.thumbnail((512, 512))
    return im


class TestSmokeTest(unittest.TestCase):
    def setUp(self):
        pass

    def test_smoke_test(self):
        result = vpdq.hamming_distance(
            "1111111111111111111111111111111111111111111111111111111111111110",
            "0000000000000000000000000000000000000000000000000000000000000000",
        )
        self.assertEqual(result, 63)

    def test_hashing(self):
        im = load_test_image()
        # A non-square image is needed to catch the width and height being mixed up.
        self.assertNotEqual(im.width, im.height)

        pdq_hash, quality = vpdq.hash_frame(im.tobytes(), im.width, im.height)
        pdq_hash = str(pdq_hash, encoding="utf-8")
        self.assertEqual(quality, 100)
        self.assertEqual(len(pdq_hash), 64)

        # Hashing a single frame must give the same hash as a video with only that frame.
        hasher = vpdq.VideoHasher(60, im.width, im.height, 1)
        hasher.hash_frame(im.tobytes())
        # The PDQ hex string is in the reverse byte order of the raw VPDQ bytes.
        self.assertEqual(bytes.fromhex(pdq_hash)[::-1], hasher.finish().bytes)

    def test_invalid_dimensions(self):
        for width, height in [(0, 0), (4, 64), (64, 4), (2**31, 2**31)]:
            with self.subTest(width=width, height=height):
                with self.assertRaises(ValueError):
                    vpdq.hash_frame(bytes(64 * 64 * 3), width, height)
                for thread_count in (1, 2):
                    with self.assertRaises(ValueError):
                        vpdq.VideoHasher(60, width, height, thread_count)

    def test_frame_buffer_size(self):
        width, height = 64, 32
        frame = random.Random(0).randbytes(width * height * 3)

        for bad_frame in (b"", frame[:-1]):
            with self.assertRaises(ValueError):
                vpdq.hash_frame(bad_frame, width, height)
            for thread_count in (1, 2):
                with self.assertRaises(ValueError):
                    vpdq.VideoHasher(60, width, height, thread_count).hash_frame(bad_frame)

        # Padding at the end is allowed and ignored.
        self.assertEqual(vpdq.hash_frame(frame + b"pad", width, height), vpdq.hash_frame(frame, width, height))

    @unittest.skip("VpdqHash iteration isn't supported anymore")
    def test_hasher(self):
        # Run multiple times to try and catch any concurrency issues.
        for _ in range(10):
            with open(Path(__file__).parent / "test.png", "rb") as f:
                data = f.read()
                im = Image.open(BytesIO(data))
                im.thumbnail((512, 512))
                im.convert("RGB")

                log.error("Start")
                thread_count = 0  # auto
                hasher = vpdq.VideoHasher(60, im.width, im.height, thread_count)
                # Hash a bunch of frames, simulating a video.
                for _ in range(100):
                    hasher.hash_frame(im.tobytes())
                log.error("Done")
                result = hasher.finish()
                for frame in result:
                    self.assertEqual(
                        frame.get_hash(),
                        "c495c53700955a3d86c257c2cddbd3ea5be02547e697a5ead2951a9702b5861f",
                    )


if __name__ == "__main__":
    unittest.main(module="test_smoketest")
