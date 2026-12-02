def count_groups(path):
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


# The check comes first: it is my prediction from notes/predictions.md.
counts = count_groups("data/subscribers.csv")

assert counts["total"] == 24
assert counts["daily-drinkers"] == 8
assert counts["tea-curious"] == 8
assert counts["gift-buyers"] == 8

print("Check passed: 24 subscribers, 8 in each group")
