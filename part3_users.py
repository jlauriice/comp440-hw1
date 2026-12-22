"""
Part 3: what tags best describe a user?

    uv run python part3_users.py

The handout's Part 3 is the spec. One piece is written for you, the piece that has to agree
with `WRITEUP.md` line for line: reading the 20 ratings out of your "My 20 ratings" slot and
adding you to the ratings table as a user of your own. Everything after that is yours.

You are added under userId 999999. Real userIds in `data/ratings.csv.gz` stop at 200,935, so
that number cannot be a real person's, and it is easy to pick out of a printout.

What this script must print, under the labels shown:

    == (1) my ratings ==
        How many ratings were read out of your slot, how many lines it could not read a
        rating from, and how many rows the ratings table has with yours in it. Twenty
        ratings is what the handout asks for; the script reports what it found and leaves
        the count to you.

    == (2) score(user, tag) ==
        Your `score(user, tag)` over the users you are looking at, your own row included.
        Write it in this file as

            score(ratings_df, tags_df, movies_df) -> DataFrame[userId, tag, score]

        one row per user-tag pair, higher score meaning the tag describes the user better.
        Print your own ten best tags, and the number of rows and distinct users it returned.
        What the score is, and why you started there, is yours and goes in `WRITEUP.md`.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from load_data import load_all

REPO = Path(__file__).resolve().parent
WRITEUP = REPO / "WRITEUP.md"

ME = 999999                 # your userId: above every real one, so it collides with nobody
SLOT = "My 20 ratings"      # the WRITEUP.md slot your ratings are read from


def read_my_ratings(writeup: Path = WRITEUP) -> tuple[pd.DataFrame, int]:
    """Your ratings from the "My 20 ratings" slot in WRITEUP.md, as movieId and rating.

    The same rule the judge uses for "My ten movies": every line in that slot starts with a
    movieId. The rating is the last number on the line, so the title between them is for
    people and may hold anything, the year included. Bare lines only: a bulleted or a
    numbered list reads as no ratings at all, or reads the list numbers as movieIds.

        296, Pulp Fiction (1994), 4.5

    A line whose last number is not a rating between 0.5 and 5.0 is left out and counted,
    because the year in a title is a number too: `296, Pulp Fiction (1994)` with the rating
    forgotten would otherwise be read as a rating of 1994. So is the `XXXX` an unfilled slot
    holds, which is why this is safe to run before you have written anything.

    Returns the ratings and how many lines were left out."""
    rows, skipped, inside = [], 0, False
    for line in writeup.read_text(encoding="utf-8").splitlines():
        if line.startswith("**"):            # a bold label opens the next slot
            inside = SLOT in line
            continue
        if not inside or not re.match(r"\s*\d", line):
            continue
        numbers = re.findall(r"\d+(?:\.\d+)?", line)
        rating = float(numbers[-1]) if len(numbers) > 1 else 0.0
        if not 0.5 <= rating <= 5.0:
            skipped += 1
            continue
        rows.append({"movieId": int(numbers[0].split(".")[0]), "rating": rating})
    return pd.DataFrame(rows, columns=["movieId", "rating"]), skipped


def add_me(ratings: pd.DataFrame, mine: pd.DataFrame) -> pd.DataFrame:
    """Your ratings appended to everybody else's, under userId ME.

    The timestamp is the newest one in the data: you rated these after everyone else did."""
    if mine.empty:
        return ratings
    mine = mine.assign(userId=ME, timestamp=int(ratings["timestamp"].max()))
    return pd.concat([ratings, mine[ratings.columns]], ignore_index=True)


# ------------------------------------------------------------------- yours to write ---

CARRY_USERS = 3   # a movie carries a cleaned tag when at least this many distinct users applied it
MIN_MOVIES = 2    # a tag counts for a user only when at least this many of their movies carry it


def carried(tags: pd.DataFrame) -> pd.DataFrame:
    """movieId, tag pairs where the movie carries the cleaned tag (Part 2's cleaning rule),
    with how many distinct users applied it there."""
    from part2_tags import clean_tags
    t = tags.assign(key=clean_tags(tags["tag"]))
    n = t.groupby(["movieId", "key"]).userId.nunique().rename("taggers").reset_index()
    return n[n.taggers >= CARRY_USERS].rename(columns={"key": "tag"})


K = 5          # improvement 1 (student's): damping, in imaginary ratings at the person's average
PENALTY = 1.5  # improvement 2 (student's): subtract PENALTY / (movies carrying the tag)


def score(ratings: pd.DataFrame, tags: pd.DataFrame, movies: pd.DataFrame, users=(ME,)):
    """The student's score(user, tag), version 3 (improvement 2): version 2's damped score
    minus a small-count penalty that fades smoothly with no cutoff:

        score_v2 - PENALTY / (number of the user's movies carrying the tag)

    so a 2-movie tag loses 0.75, a 6-movie tag 0.25, a 20-movie tag 0.075."""
    out = score_v2(ratings, tags, movies, users=users)
    out["score"] = out["score"] - PENALTY / out["movies"]
    return out


def score_v2(ratings: pd.DataFrame, tags: pd.DataFrame, movies: pd.DataFrame, users=(ME,)):
    """The student's score(user, tag), version 2 (improvement 1): version 1's average,
    damped toward the person's own average rating with K imaginary ratings:

        (sum of their ratings on carrying movies + K * their mean rating)
        / (number of carrying movies + K)

    Same carrying rule (3+ distinct users) and the same 2-movie floor."""
    mine = ratings[ratings.userId.isin(list(users))][["userId", "movieId", "rating"]]
    prior = mine.groupby("userId").rating.mean().rename("prior")
    joined = mine.merge(carried(tags)[["movieId", "tag"]], on="movieId")
    out = (joined.groupby(["userId", "tag"])
           .agg(total=("rating", "sum"), movies=("movieId", "nunique")).reset_index()
           .join(prior, on="userId"))
    out["score"] = (out.total + K * out.prior) / (out.movies + K)
    out = out[out.movies >= MIN_MOVIES].reset_index(drop=True)
    return out[["userId", "tag", "score", "movies"]]


def score_v1(ratings: pd.DataFrame, tags: pd.DataFrame, movies: pd.DataFrame, users=(ME,)):
    """The student's score(user, tag), version 1, kept for before/after:

        the user's average rating over their rated movies that carry the cleaned tag
        (3+ distinct users applied it), kept only when 2+ of their movies carry it.

    Computed for the given users only: joining every rating to its carried tags for all
    23,443 users would be about 150 million rows. Returns userId, tag, score, plus the
    helper column movies (how many of the user's movies carry the tag)."""
    mine = ratings[ratings.userId.isin(list(users))][["userId", "movieId", "rating"]]
    joined = mine.merge(carried(tags)[["movieId", "tag"]], on="movieId")
    out = (joined.groupby(["userId", "tag"])
           .agg(score=("rating", "mean"), movies=("movieId", "nunique")).reset_index())
    return out[out.movies >= MIN_MOVIES].reset_index(drop=True)


JUDGED_USERS = [ME, 15875, 17035, 10202, 109606, 131116]   # the student's six
N_TOP, N_MID, N_LOW = 15, 10, 10                             # the student's split
N_FILMS = 5


def description(ratings, movies, user):
    """The student's description rule: rating count, then top 5 films with ratings, highest
    rating first, ties to the most-rated film in the dataset, then the lower movieId."""
    titles = movies.set_index("movieId")["title"]
    popularity = ratings.groupby("movieId").size()
    mine = ratings[ratings.userId == user]
    films = (mine.assign(pop=mine.movieId.map(popularity))
             .sort_values(["rating", "pop", "movieId"], ascending=[False, False, True])
             .head(N_FILMS))
    listed = "; ".join(f"{titles.get(r.movieId, r.movieId)} ({r.rating:.1f})"
                       for r in films.itertuples())
    return f"{len(mine):,} ratings. Top {N_FILMS} rated films: {listed}"


def pick_tags(sc_user, vocab_by_key):
    """The student's 15 top / 10 mid / 10 low over the user's scored vocabulary tags, in the
    viewer's order (score, then movies carrying it, then tag). Mid is the 10 closest to the
    middle rank. Returns vocabulary spellings, with the group each came from."""
    v = (sc_user[sc_user.tag.isin(vocab_by_key)]
         .sort_values(["score", "movies", "tag"], ascending=[False, False, True])
         .reset_index(drop=True))
    n = len(v)
    top = list(range(min(N_TOP, n)))
    low = [i for i in range(max(n - N_LOW, 0), n) if i not in top]
    rest = [i for i in range(n) if i not in top and i not in low]
    mid_rank = (n - 1) / 2
    mid = sorted(sorted(rest, key=lambda i: (abs(i - mid_rank), i))[:N_MID])
    groups = {i: "top" for i in top} | {i: "mid" for i in mid} | {i: "low" for i in low}
    return [(vocab_by_key[v.tag[i]], g, v.score[i], i + 1, n) for i, g in sorted(groups.items())]


def write_users_csv(ratings, tags, movies, path=REPO / "judge" / "users.csv"):
    """judge/users.csv: id, description, tags (vocabulary spellings, alphabetical, '|').

    Written once, from score() version 1. Once the judge has rated it, the file is kept as
    it is, so later versions of score() are compared against the same judged pairs."""
    if path.exists():
        print(f"  {path.relative_to(REPO)} already exists and the judge has rated it; kept "
              f"as it is. Delete it only to rebuild before a new judge run.")
        return None
    from part2_tags import key_for
    vocab = [v.strip() for v in open(REPO / "judge" / "vocabulary.txt", encoding="utf-8")
             if v.strip()]
    vocab_by_key = {k: v for v, k in key_for(vocab, tags).items()}
    sc = score(ratings, tags, movies, users=JUDGED_USERS)
    rows, picks = [], []
    for u in JUDGED_USERS:
        chosen = pick_tags(sc[sc.userId == u], vocab_by_key)
        picks += [(u, *c) for c in chosen]
        rows.append({"id": u, "description": description(ratings, movies, u),
                     "tags": "|".join(sorted(c[0] for c in chosen))})
    pd.DataFrame(rows).to_csv(path, index=False)
    picked = pd.DataFrame(picks, columns=["userId", "tag", "group", "score", "rank", "of"])
    picked.to_csv(REPO / "judge" / "users_picks.csv", index=False)
    print(f"  wrote {path.relative_to(REPO)}: {len(rows)} people, "
          f"{sum(len(r['tags'].split('|')) for r in rows)} tag ratings to ask for")
    print(picked.groupby(["userId", "group"]).size().unstack(fill_value=0).to_string())
    return picked


BIG_MISS = 1.5   # the student's threshold: |score - judge| at or above this is a big miss


def compare_with_judge(ratings, tags, movies,
                       picks_path=REPO / "judge" / "users_picks.csv",
                       judged_path=REPO / "judge" / "ratings_users.csv"):
    """Section (4): the student's score(user, tag) beside the judge's 1-5 rating on every
    judged pair. Disagreement = score - judge rating (positive: score rated the tag higher).
    Big miss: |difference| >= BIG_MISS."""
    if not judged_path.exists():
        print("  judge/ratings_users.csv is missing; run the judge on judge/users.csv first.")
        return None
    from part2_tags import key_for
    picks = pd.read_csv(picks_path, keep_default_na=False)[["userId", "tag", "group"]]
    # the CURRENT score() for each judged pair, so an improved score is compared fresh
    keys = key_for(sorted(picks.tag.unique()), tags)
    now = score(ratings, tags, movies, users=sorted(picks.userId.unique()))
    now = now.set_index(["userId", "tag"])["score"]
    picks["score"] = [now.get((u, keys[t]), float("nan")) for u, t in zip(picks.userId, picks.tag)]
    unscored = int(picks.score.isna().sum())
    judged = pd.read_csv(judged_path, keep_default_na=False).rename(
        columns={"id": "userId", "rating": "judge"})
    both = picks.merge(judged, on=["userId", "tag"], how="inner")
    both["diff"] = both["score"] - both["judge"]
    both["big_miss"] = both["diff"].abs() >= BIG_MISS
    both.to_csv(REPO / "user_agreement.csv", index=False)
    if unscored:
        print(f"  {unscored} judged pair(s) have no score under the current score(); "
              f"they are left out of the differences below.")
        both = both.dropna(subset=["score"])
    print(f"  {len(both)} pairs matched of {len(picks)} picked and {len(judged)} judged; "
          f"difference = score - judge; big miss = |difference| >= {BIG_MISS}")
    print("  -- per person --")
    per = both.groupby("userId").agg(pairs=("diff", "size"), mean_diff=("diff", "mean"),
                                     mean_abs_diff=("diff", lambda d: d.abs().mean()),
                                     big_misses=("big_miss", "sum"))
    print(per.round(2).to_string())
    print("  -- by group (top / mid / low), all six people --")
    grp = both.groupby("group").agg(pairs=("diff", "size"), mean_score=("score", "mean"),
                                    mean_judge=("judge", "mean"), mean_diff=("diff", "mean"),
                                    big_misses=("big_miss", "sum"))
    print(grp.reindex(["top", "mid", "low"]).round(2).to_string())
    print(f"  -- big misses, largest |difference| first --")
    big = both[both.big_miss].assign(a=both["diff"].abs()).sort_values(
        ["a", "userId", "tag"], ascending=[False, True, True])
    print(f"  {'userId':>7} {'tag':26s} {'group':5s} {'score':>6} {'judge':>6} {'diff':>6}")
    for r in big.itertuples():
        print(f"  {r.userId:>7} {r.tag[:26]:26s} {r.group:5s} {r.score:>6.2f} {r.judge:>6} "
              f"{r.diff:>+6.2f}")
    print("  wrote user_agreement.csv: every judged pair with both numbers")
    return both


def part3_users(ratings, tags, movies, links):
    print("== (1) my ratings ==")
    mine, skipped = read_my_ratings()
    print(f'{len(mine)} rating(s) read from the "{SLOT}" slot in WRITEUP.md.')
    if not len(mine):
        print(f'Nothing was read out of the "{SLOT}" slot. It is read one rating to a line, '
              f"with no bullets and no numbering: the movieId first, then the title, then "
              f"your rating, as in `296, Pulp Fiction (1994), 4.5`.")
    if skipped:
        print(f"{skipped} line(s) in that slot had no rating between 0.5 and 5.0 at the "
              f"end and were left out.")
    ratings = add_me(ratings, mine)
    if len(mine):
        print(f"{len(ratings):,} ratings with yours in, as userId {ME}.")
    else:
        print(f"{len(ratings):,} ratings, none of them yours yet.")

    print("== (2) score(user, tag) ==")
    sc = score(ratings, tags, movies)
    print(f"  {len(sc):,} rows, {sc.userId.nunique()} distinct user(s)")
    top = sc[sc.userId == ME].sort_values(["score", "movies", "tag"],
                                          ascending=[False, False, True]).head(10)
    print(f"  my ten best tags (userId {ME}); tag is the cleaned key:")
    print(f"  {'tag':28s} {'score':>6} {'my movies carrying it':>22}")
    for r in top.itertuples():
        print(f"  {r.tag[:28]:28s} {r.score:>6.2f} {r.movies:>22}")

    print("== (3) judge/users.csv ==")
    write_users_csv(ratings, tags, movies)

    print("== (4) my score against the judge ==")
    compare_with_judge(ratings, tags, movies)


if __name__ == "__main__":
    ratings, tags, movies, links = load_all()
    part3_users(ratings, tags, movies, links)
