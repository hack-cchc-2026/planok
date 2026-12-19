import math

TOTAL_BASIS_POINTS = 10_000


def allocate_largest_remainder(shares: list[float], total: int = TOTAL_BASIS_POINTS) -> list[int]:
    """Reparte `total` en enteros proporcionales a `shares` que suman exactamente `total`.

    Método de mayor resto: cada parte toma su piso y las unidades que faltan van a los mayores
    decimales (en empate, a la que aparece primero). Sin partes positivas, todo queda en 0.
    """
    positive = [max(share, 0.0) for share in shares]
    share_sum = sum(positive)
    if share_sum <= 0:
        return [0] * len(shares)

    exact = [share * total / share_sum for share in positive]
    allocated = [math.floor(value) for value in exact]
    missing = total - sum(allocated)
    by_remainder = sorted(range(len(exact)), key=lambda index: (-(exact[index] - allocated[index]), index))

    for index in by_remainder[:missing]:
        allocated[index] += 1

    return allocated
