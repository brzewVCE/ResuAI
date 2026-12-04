"""UUID v7: identyfikatory nadawane wyłącznie przez serwer, sortowalne po czasie."""

import os
import time
import uuid

VERSION_7_SHIFT = 76
RANDOM_A_SHIFT = 64
VARIANT_SHIFT = 62
TIMESTAMP_SHIFT = 80


def new_id() -> str:
    """UUID v7: 48 bitów czasu w ms, wersja 7, wariant RFC, reszta losowa."""
    timestamp_ms = int(time.time() * 1000)
    random_bits = int.from_bytes(os.urandom(10), "big")

    random_a = (random_bits >> 62) & 0x0FFF
    random_b = random_bits & ((1 << 62) - 1)

    value = (
        (timestamp_ms << TIMESTAMP_SHIFT)
        | (0x7 << VERSION_7_SHIFT)
        | (random_a << RANDOM_A_SHIFT)
        | (0b10 << VARIANT_SHIFT)
        | random_b
    )
    return str(uuid.UUID(int=value))
