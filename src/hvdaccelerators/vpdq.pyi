"""
hvdaccelerators contains C++ implementations of Hydrus Video Deduplicator algorithms to improve performance.
"""
from __future__ import annotations
import collections.abc
import typing
__all__: list[str] = ['PdqHash256', 'VideoHasher', 'VpdqHash', 'VpdqSearcher', 'hammingDistanceStrings', 'hamming_distance', 'hash_frame', 'matchHash', 'matchHashBytes', 'vpdqFeature']
class VpdqHash:
    __hash__: typing.ClassVar[None]  # type: ignore[assignment]
    bytesPerPdqHash: typing.ClassVar[int] = 32
    bytes: bytes
    @staticmethod
    def from_bytes(arg0: bytes) -> VpdqHash:
        ...
    @staticmethod
    def from_string(arg0: str) -> VpdqHash:
        ...
    def __eq__(self, arg0: VpdqHash) -> bool:
        ...
    def __init__(self) -> None:
        ...
    def __len__(self) -> int:
        ...
    def __ne__(self, arg0: VpdqHash) -> bool:
        ...
    def __repr__(self) -> str:
        ...
    def __str__(self) -> str:
        ...
    def empty(self) -> bool:
        ...
    @property
    def pdqHashes(self) -> bytes:
        ...
class PdqHash256:
    HASH256_HEX_NUM_NYBBLES: typing.ClassVar[int] = 64
    @staticmethod
    def fromHexString(arg0: str) -> PdqHash256:
        ...
    def __init__(self) -> None:
        ...
    def __repr__(self) -> str:
        ...
    def __str__(self) -> str:
        ...
    def hammingDistanceLE(self, arg0: PdqHash256, arg1: typing.SupportsFloat | typing.SupportsIndex) -> bool:
        ...
    def toHexString(self) -> str:
        ...
class VideoHasher:
    @typing.overload
    def __init__(self, arg0: typing.SupportsFloat | typing.SupportsIndex, arg1: typing.SupportsInt | typing.SupportsIndex, arg2: typing.SupportsInt | typing.SupportsIndex) -> None:
        ...
    @typing.overload
    def __init__(self, arg0: typing.SupportsFloat | typing.SupportsIndex, arg1: typing.SupportsInt | typing.SupportsIndex, arg2: typing.SupportsInt | typing.SupportsIndex, arg3: typing.SupportsInt | typing.SupportsIndex) -> None:
        ...
    def finish(self) -> VpdqHash:
        ...
    def hash_frame(self, arg0: bytes) -> None:
        ...
class vpdqFeature:
    @staticmethod
    def from_str(arg0: str) -> vpdqFeature:
        ...
    def __init__(self) -> None:
        ...
    def __repr__(self) -> str:
        ...
    def __str__(self) -> str:
        ...
    def get_hash(self) -> str:
        ...
    def to_string(self) -> str:
        ...
    @property
    def pdqHash(self) -> PdqHash256:
        ...
class VpdqSearcher:
    """
    Searches a collection of VPDQ hashes for the hashes similar to another VPDQ hash.
    """
    def __init__(self, hashes: collections.abc.Sequence[bytes]) -> None:
        ...
    def __len__(self) -> int:
        ...
    def search(self, hash: bytes, distance_tolerance: typing.SupportsInt | typing.SupportsIndex, min_similarity: typing.SupportsInt | typing.SupportsIndex) -> list[tuple[int, int]]:
        """
        Get the index and similarity of every hash with at least the min provided similarity
        """
def hammingDistanceStrings(arg0: str, arg1: str) -> int:
    """
    Calculate the hamming distance between two PDQ hashes.
    """
def hamming_distance(arg0: str, arg1: str) -> int:
    """
    Calculate the hamming distance between two PDQ hashes.
    """
def hash_frame(arg0: bytes, arg1: typing.SupportsInt | typing.SupportsIndex, arg2: typing.SupportsInt | typing.SupportsIndex) -> tuple[bytes, int]:
    """
    hash a frame
    """
def matchHash(arg0: VpdqHash, arg1: VpdqHash, arg2: typing.SupportsInt | typing.SupportsIndex) -> int:
    """
    Calculate the similarity between two VPDQ hashes.
    """
def matchHashBytes(arg0: bytes, arg1: bytes, arg2: typing.SupportsInt | typing.SupportsIndex) -> int:
    """
    Calculate the similarity between two VPDQ hashes (raw bytes).
    """
