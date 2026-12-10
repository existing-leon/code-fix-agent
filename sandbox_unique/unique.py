def unique(items: list[str]) -> list[str]:
    """去重，并保留第一次出现的顺序。"""
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result