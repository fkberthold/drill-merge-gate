"""Batching, and the one branch that tells 3.11 from 3.12."""

try:  # itertools.batched arrived in 3.12
    from itertools import batched
except ImportError:  # Python 3.11
    from itertools import islice

    def batched(iterable, n):
        it = iter(iterable)
        while chunk := tuple(islice(it, n)):
            yield chunk


def pallets(parcels, per_pallet: int = 3) -> list[list]:
    """Group parcels onto pallets, in order, last one short."""
    return [list(chunk) for chunk in batched(parcels, per_pallet)]
