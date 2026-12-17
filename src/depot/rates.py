"""Freight quotes. Six lines of arithmetic, so one edit fails one test."""

CARRIERS = {"RDX": 420, "NLS": 390, "TRC": 455}


def quote(carrier: str, kg: float) -> int:
    """Price in cents. Billed weight has a floor of one kilogram."""
    billed = max(kg, 1.0)
    return round(CARRIERS[carrier] * billed)


def cheapest(kg: float) -> str:
    return min(CARRIERS, key=lambda c: quote(c, kg))
