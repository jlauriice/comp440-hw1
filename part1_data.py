"""
Part 1: whose data is this?

    uv run python part1_data.py

Write your own cut rule and your two checks before you run anything here. Doing it in that
order is what Part 1 is asking for. What this script must print, under the labels shown:

    == (a) how much ==
        Rows in each of the four files, distinct users, distinct movies, and the share of
        all 32,000,204 MovieLens ratings this set holds.

    == (b) spread ==
        Ratings per user and ratings per movie: median, minimum and maximum of each. Tag
        applications per user and per movie: the same three. How many of the users who
        rated anything ever applied a tag, as a count and as a share.

    == (c) top tags, two ways ==
        The 20 most-used tags by number of applications, and the 20 most-used tags by number
        of distinct users who applied them. Print the two lists one after the other, with
        both numbers on every row, so you can see where a tag's two ranks differ.

    == (d) two checks ==
        Two claims from (a) to (c) re-derived by a route that does not reuse the code that
        produced them, printed with both numbers side by side and the word MATCH or DIFFER.
        Targets that exist in this data: the share of all 32M ratings the set holds
        (`data/README.md` says 15.6 percent); the number of distinct users who applied a
        tag (14,019); the rating count of the least-rated kept movie (83); the 6 tag
        rows whose text is literally `NA`, which vanish if a reader is built without
        `keep_default_na=False`.

No figures are required in Part 1. `WRITEUP.md` takes one interesting thing from
`data/README.md`, your own cut rule and the rule you rejected, how `data/make_compact.py`'s
rule differs from yours, and your two checks.
"""

import csv
import gzip

from load_data import DATA, load_all

FULL_ML32M_RATINGS = 32_000_204   # data/LICENSE.txt, line 4


def three(counts):
    """Median, minimum and maximum of a Series of per-user or per-movie counts."""
    return f"median {counts.median():,.0f}, min {counts.min():,}, max {counts.max():,}"


def part1_data(ratings, tags, movies, links):
    print("== (a) how much ==")
    for name, df in (("ratings.csv.gz", ratings), ("tags.csv.gz", tags),
                     ("movies.csv", movies), ("links.csv", links)):
        print(f"  {name:15s} {len(df):>10,} rows")
    users = ratings.userId.nunique()
    print(f"  distinct users (in ratings):  {users:,}")
    print(f"  distinct movies (in ratings): {ratings.movieId.nunique():,}")
    share = len(ratings) / FULL_ML32M_RATINGS
    print(f"  share of all {FULL_ML32M_RATINGS:,} MovieLens 32M ratings: {share:.2%}")

    print("== (b) spread ==")
    print(f"  ratings per user:          {three(ratings.groupby('userId').size())}")
    print(f"  ratings per movie:         {three(ratings.groupby('movieId').size())}")
    print(f"  tag applications per user (taggers only):  {three(tags.groupby('userId').size())}")
    print(f"  tag applications per movie (tagged only):  {three(tags.groupby('movieId').size())}")
    raters = set(ratings.userId.unique())
    taggers_who_rated = raters & set(tags.userId.unique())
    print(f"  users who rated anything: {len(raters):,}; of them ever applied a tag: "
          f"{len(taggers_who_rated):,} ({len(taggers_who_rated) / len(raters):.1%})")

    print("== (c) top tags, two ways ==")
    print("  Raw tag strings, exactly as typed: 'Cult classic' and 'cult classic' are two rows.")
    per_tag = tags.groupby("tag").agg(applications=("userId", "size"),
                                      users=("userId", "nunique"))
    for title, col in (("by applications", "applications"), ("by distinct users", "users")):
        print(f"  -- top 20 {title} --")
        print(f"  {'tag':30s} {'applications':>12s} {'users':>7s}")
        top = per_tag.sort_values([col, "applications" if col == "users" else "users"],
                                  ascending=False).head(20)
        for tag, row in top.iterrows():
            print(f"  {tag[:30]:30s} {row.applications:>12,} {row.users:>7,}")

    print("== (d) two checks ==")
    # Both checks read the raw gzip file with the csv module: no pandas, no load_data reader.
    na_raw, users_raw = 0, set()
    with gzip.open(DATA / "tags.csv.gz", "rt", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            users_raw.add(int(row["userId"]))
            if row["tag"] == "NA":
                na_raw += 1

    def report(label, claude, check):
        verdict = "MATCH" if claude == check else "DIFFER"
        print(f"  {label}: Claude (pandas) {claude:,} | check (gzip + csv) {check:,}  {verdict}")

    report("tag rows whose text is literally NA", int((tags.tag == "NA").sum()), na_raw)
    report("distinct users who applied a tag  ", tags.userId.nunique(), len(users_raw))


if __name__ == "__main__":
    ratings, tags, movies, links = load_all()
    part1_data(ratings, tags, movies, links)
