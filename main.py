"""
Future Arts: currents of art fields, a basic version

The full project measures how strongly 34 art fields of the future (video art,
computer art, net art, bio art, AI art and others) have been present from 1950
to today, and draws each field as a current.

This program shows the method for eight fields, by decade:

  1. Papers: scholarly works per million published that year, found by
     searching for each field’s names.
  2. The AI check: a sample of the works found was judged for relevance, and
     only the share judged relevant is kept.
  3. Books: how often each field’s names appear in books, per billion words.
  4. Exhibitions: exhibition catalogues under each field’s subject heading in
     the Library of Congress, as a share of all exhibition catalogues.
  5. Each measure is put on a scale from 0 to 1 (a log scale, so that the
     largest fields do not flatten all the others).
  6. The three measures are combined: papers 0.42, books 0.28, exhibitions
     0.30. Where a measure has no data, the others share its weight.
  7. The result is printed as a table and drawn as currents.

The figures are decade averages taken from the project’s real data.
None means no data (for example, before a field had a subject heading).
"""

import math

DECADES = [1960, 1970, 1980, 1990, 2000, 2010, 2020]

WEIGHTS = {"papers": 0.42, "books": 0.28, "exhibitions": 0.30}

FIELDS = {
    "Programmed Art": {
        "papers": [0.0, 0.11, 0.0, 0.0, 0.06, 0.25, 0.28],
        "relevant": [0.75, 0.75, 0.75, 0.75, 0.75, 0.73, 0.75],
        "books": [2.1, 1.44, 0.9, 0.75, 1.14, 1.39, 7.44],
        "catalogues": [12, 10, 2, 3, 11, 21, 3],
        "all_catalogues": [1726, 6290, 7469, 11110, 14054, 15559, 4386],
    },
    "Video Art": {
        "papers": [0.0, 1.99, 5.5, 9.87, 16.87, 28.87, 23.75],
        "relevant": [0.89, 0.82, 0.91, 0.95, 0.77, 0.86, 0.82],
        "books": [3.04, 45.15, 120.21, 158.52, 215.37, 133.34, 141.82],
        "catalogues": [None, 28, 41, 93, 303, 273, 71],
        "all_catalogues": [None, 5052, 7469, 11110, 14054, 15559, 4386],
    },
    "Computer Art": {
        "papers": [1.91, 3.73, 9.29, 7.08, 4.45, 4.84, 4.47],
        "relevant": [0.29, 0.77, 0.73, 0.45, 0.41, 0.59, 0.5],
        "books": [19.06, 56.76, 60.26, 75.98, 49.83, 36.52, 29.36],
        "catalogues": [None, 2, 14, 14, 62, 63, 21],
        "all_catalogues": [None, 5914, 7469, 11110, 14054, 15559, 4386],
    },
    "Interactive Art": {
        "papers": [0.0, 0.49, 0.43, 3.93, 14.0, 21.88, 20.97],
        "relevant": [0.74, 0.71, 0.67, 0.77, 0.86, 0.64, 0.64],
        "books": [0.21, 0.85, 3.1, 18.7, 39.59, 41.97, 45.38],
        "catalogues": [None, None, None, 3, 18, 20, 8],
        "all_catalogues": [None, None, None, 3758, 14054, 15559, 4386],
    },
    "Net Art": {
        "papers": [0.0, 0.66, 0.07, 0.92, 6.79, 5.89, 5.38],
        "relevant": [0.52, 0.12, 0.52, 0.64, 0.77, 0.55, 0.27],
        "books": [0.59, 0.24, 0.27, 3.54, 27.64, 24.7, 21.85],
        "catalogues": [None, None, None, None, 1, 5, 3],
        "all_catalogues": [None, None, None, None, 7854, 15559, 4386],
    },
    "Bio Art": {
        "papers": [0.0, 0.0, 0.15, 0.23, 2.09, 5.36, 5.69],
        "relevant": [0.61, 0.61, 0.61, 0.38, 0.55, 0.73, 0.68],
        "books": [0.29, 0.31, 0.46, 0.64, 7.18, 16.08, 25.24],
        "catalogues": [None, None, None, None, 2, 2, 1],
        "all_catalogues": [None, None, None, None, 7854, 15559, 4386],
    },
    "AI Art": {
        "papers": [0.2, 0.0, 0.06, 0.14, 0.02, 0.31, 14.69],
        "relevant": [0.71, 0.71, 0.71, 0.71, 0.71, 0.73, 0.77],
        "books": [0.02, 0.01, 0.04, 0.07, 0.02, 0.11, 1.12],
        "catalogues": [None, None, None, None, None, None, 2],
        "all_catalogues": [None, None, None, None, None, None, 468],
    },
    "Crypto Art": {
        "papers": [0.0, 0.0, 0.0, 0.0, 0.0, 0.05, 4.43],
        "relevant": [0.81, 0.81, 0.81, 0.81, 0.81, 0.43, 0.91],
        "books": [0.0, 0.0, 0.02, 0.0, 0.0, 0.02, 9.57],
        "catalogues": [None, None, None, None, None, None, None],
        "all_catalogues": [None, None, None, None, None, None, None],
    },
}

# Characters for the currents, from weakest to strongest
LEVELS = " ▁▂▃▄▅▆▇█"


def checked_papers(field):
    """Steps 1 and 2: keep only the share of papers judged relevant."""
    result = []
    for i in range(len(DECADES)):
        result.append(field["papers"][i] * field["relevant"][i])
    return result


def exhibition_share(field):
    """Step 4: catalogues for the field as a share of all catalogues."""
    result = []
    for i in range(len(DECADES)):
        if field["catalogues"][i] is None:
            result.append(None)
        else:
            result.append(field["catalogues"][i] / field["all_catalogues"][i])
    return result


def middle_value(numbers):
    """The median of a list of numbers."""
    numbers = sorted(numbers)
    return numbers[len(numbers) // 2]


def log_scale(table):
    """Step 5: put one measure, for all fields, on a scale from 0 to 1.
    Values are compared with the middle value of the whole measure, then
    the logarithm keeps the largest fields from flattening the rest."""
    positive = []
    for values in table.values():
        for v in values:
            if v is not None and v > 0:
                positive.append(v)
    reference = middle_value(positive)
    top = 0
    for values in table.values():
        for v in values:
            if v is not None:
                top = max(top, math.log(1 + v / reference))
    scaled = {}
    for name, values in table.items():
        scaled[name] = []
        for v in values:
            if v is None:
                scaled[name].append(None)
            else:
                scaled[name].append(math.log(1 + v / reference) / top)
    return scaled


def combine(papers, books, exhibitions):
    """Step 6: weighted mean of the measures that have data."""
    strength = []
    for i in range(len(DECADES)):
        total = 0
        weight_used = 0
        for measure, values in (("papers", papers), ("books", books), ("exhibitions", exhibitions)):
            if values[i] is not None:
                total += WEIGHTS[measure] * values[i]
                weight_used += WEIGHTS[measure]
        strength.append(total / weight_used)
    return strength


def draw_current(values):
    """Step 7: one character per decade, five times over, so the current reads as a band."""
    line = ""
    for v in values:
        level = round(v * (len(LEVELS) - 1))
        line += LEVELS[level] * 5 + " "
    return line


def main():
    papers, books, exhibitions = {}, {}, {}
    for name, field in FIELDS.items():
        papers[name] = checked_papers(field)
        books[name] = field["books"]
        exhibitions[name] = exhibition_share(field)

    papers = log_scale(papers)
    books = log_scale(books)
    exhibitions = log_scale(exhibitions)

    strength = {}
    for name in FIELDS:
        strength[name] = combine(papers[name], books[name], exhibitions[name])

    header = " " * 17 + "".join(f"{d}s " for d in DECADES)
    print("Future Arts: strength of each field by decade (0 to 1)")
    print()
    print(header)
    for name in FIELDS:
        print(f"{name:<17}" + "".join(f"{v:5.2f} " for v in strength[name]))
    print()
    print("The same, drawn as currents")
    print()
    print(header)
    for name in FIELDS:
        print(f"{name:<17}" + draw_current(strength[name]))


if __name__ == "__main__":
    main()
