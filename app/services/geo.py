"""Cálculos geográficos: distância (haversine) e geocerca."""

import math

RAIO_TERRA_M = 6_371_000.0


def distancia_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distância em metros entre dois pontos (fórmula de haversine)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * RAIO_TERRA_M * math.asin(math.sqrt(a))


def dentro_da_geocerca(lat: float, lon: float, centro_lat: float, centro_lon: float, raio_m: float) -> tuple[bool, float]:
    d = distancia_m(lat, lon, centro_lat, centro_lon)
    return d <= raio_m, d
