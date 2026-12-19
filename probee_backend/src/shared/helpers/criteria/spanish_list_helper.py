import re

_CODE_NUMBER = re.compile(r"^(.*?)(\d+)$")


def join_spanish(items: list[str]) -> str:
    """"a", "a y b", "a, b y c"."""
    if len(items) <= 1:
        return "".join(items)
    return f"{', '.join(items[:-1])} y {items[-1]}"


def code_sort_key(code: str) -> tuple[str, int]:
    match = _CODE_NUMBER.match(code)
    return (match.group(1), int(match.group(2))) if match else (code, 0)


def describe_codes(codes: list[str]) -> str:
    """Códigos sin repetir y en orden: "TD-01 a TD-08" si son correlativos, si no "M-1, M-3 y M-4"."""
    unique = sorted(set(codes), key=code_sort_key)
    if len(unique) <= 2:
        return join_spanish(unique)
    keys = [code_sort_key(code) for code in unique]
    prefixes = {prefix for prefix, _ in keys}
    numbers = [number for _, number in keys]
    if len(prefixes) == 1 and numbers == list(range(numbers[0], numbers[0] + len(numbers))):
        return f"{unique[0]} a {unique[-1]}"
    return join_spanish(unique)
