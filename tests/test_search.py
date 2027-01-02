from __future__ import annotations

import random
import unittest

from hvdaccelerators import vpdq

TOLERANCE = 31


def flip_bits(frame: bytes, count: int, rng: random.Random) -> bytes:
    bits = int.from_bytes(frame, "little")
    for bit in rng.sample(range(256), count):
        bits ^= 1 << bit
    return bits.to_bytes(32, "little")


def brute_force(hashes: list[bytes], query: bytes, min_similarity: int) -> list[tuple[int, int]]:
    result = []
    for i, target in enumerate(hashes):
        similarity = max(
            vpdq.matchHashBytes(query, target, TOLERANCE),
            vpdq.matchHashBytes(target, query, TOLERANCE),
        )
        if similarity >= min_similarity:
            result.append((i, similarity))
    return result


class TestVpdqSearcher(unittest.TestCase):
    def test_same_as_comparing_every_hash(self):
        rng = random.Random(0)
        frames = [rng.randbytes(32) for _ in range(30)]
        hashes = [b""]
        for _ in range(150):
            # Flip a number of bits close to the tolerance so that there are frames on both sides of it.
            video = [flip_bits(rng.choice(frames), rng.randint(0, 40), rng) for _ in range(rng.randint(1, 20))]
            hashes.append(b"".join(video))

        searcher = vpdq.VpdqSearcher(hashes)
        self.assertEqual(len(searcher), len(hashes))
        num_matches = 0
        for min_similarity in (0, 1, 50, 100):
            for query in hashes:
                expected = brute_force(hashes, query, min_similarity)
                self.assertEqual(searcher.search(query, TOLERANCE, min_similarity), expected)
                num_matches += len(expected)
        self.assertGreater(num_matches, 0)

    def test_tolerance(self):
        rng = random.Random(0)
        frame = rng.randbytes(32)
        searcher = vpdq.VpdqSearcher([flip_bits(frame, count, rng) for count in (0, 30, 31)])
        # The distance must be less than the tolerance.
        self.assertEqual(searcher.search(frame, 31, 1), [(0, 100), (1, 100)])

    def test_order_does_not_matter(self):
        rng = random.Random(0)
        video = rng.randbytes(32 * 10)
        clip = video[:32]
        self.assertEqual(vpdq.VpdqSearcher([video]).search(clip, TOLERANCE, 1), [(0, 100)])
        self.assertEqual(vpdq.VpdqSearcher([clip]).search(video, TOLERANCE, 1), [(0, 100)])

    def test_empty(self):
        frame = bytes(32)
        self.assertEqual(vpdq.VpdqSearcher([]).search(frame, TOLERANCE, 0), [])
        # Videos can have no frames that are good enough quality. They aren't similar to anything, even each other.
        searcher = vpdq.VpdqSearcher([b"", frame])
        self.assertEqual(searcher.search(b"", TOLERANCE, 1), [])
        self.assertEqual(searcher.search(frame, TOLERANCE, 1), [(1, 100)])

    def test_bad_length(self):
        with self.assertRaises(ValueError):
            vpdq.VpdqSearcher([bytes(32), bytes(31)])
        with self.assertRaises(ValueError):
            vpdq.VpdqSearcher([bytes(32)]).search(bytes(33), TOLERANCE, 1)


if __name__ == "__main__":
    unittest.main(module="test_search")
