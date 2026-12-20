def join_page_numbers(numbers: list[int], capitalize: bool = False) -> str:
    """«la página 3», «las páginas 4 a 6» o «las páginas 1, 4 a 6 y 9»: tramos seguidos se juntan."""
    ordered = sorted(set(numbers))
    spans: list[str] = []
    start = previous = ordered[0]
    for number in [*ordered[1:], None]:
        if number is not None and number == previous + 1:
            previous = number
            continue
        spans.append(str(start) if start == previous else f"{start} a {previous}")
        if number is not None:
            start = previous = number
    joined = spans[0] if len(spans) == 1 else f"{', '.join(spans[:-1])} y {spans[-1]}"
    text = f"la página {joined}" if len(ordered) == 1 else f"las páginas {joined}"
    return text[0].upper() + text[1:] if capitalize else text
