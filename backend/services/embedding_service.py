import hashlib
import math
import re


_EMBEDDING_SIZE = 384


def generate_embedding(text: str) -> list[float]:
    """Create a deterministic, local term vector without downloading a model."""
    vector = [0.0] * _EMBEDDING_SIZE
    tokens = re.findall(r"[a-z0-9]+", text.lower())

    for token in tokens:
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest, "little") % _EMBEDDING_SIZE
        vector[index] += 1.0

    magnitude = math.sqrt(sum(value * value for value in vector))
    if magnitude:
        vector = [value / magnitude for value in vector]

    return vector
