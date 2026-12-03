def count_groups(path: str) -> dict[str, int]:
    file = open(path, encoding="utf-8")
    lines = file.readlines()
    file.close()

    counts = {"total": 0}
    for line in lines[1:]:
        parts = line.strip().split(",")
        group = parts[3]
        counts["total"] = counts["total"] + 1
        if group in counts:
            counts[group] = counts[group] + 1
        else:
            counts[group] = 1
    return counts
