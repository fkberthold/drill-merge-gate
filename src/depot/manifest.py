"""Batching, and the one branch that tells 3.11 from 3.12."""

from itertools import batched  # 3.12 and up only


def pallets(parcels, per_pallet: int = 3) -> list[list]:
    """Group parcels onto pallets, in order, last one short."""
    return [list(chunk) for chunk in batched(parcels, per_pallet)]
