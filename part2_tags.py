"""
Part 2: what tags best describe a movie?

    uv run python part2_tags.py

Steps 1 to 4 of the handout's Part 2 live here, plus the scores and the rankings that steps 5
and 6 need. The judge itself runs through `/judge`, and its answer is read through
`agreement.py` and `results_viewer.py`. What this script must print, under the labels shown,
and what it must write:

    == (1) the obvious answer ==
        Your chosen movie's title, its rating count and its tag-application count, then
        every tag applied to it with how many times it was applied, most-applied first.
        Pick a movie with at least 500 ratings and 30 tag applications. The most misleading
        entry in that list is your sentence in `WRITEUP.md`, not this script's.

    == (2) up close ==
        The numbers behind the one required figure and the two tables, so that everything
        shown here has printed output a reader can check it against. Write, to `figures/`:

            figures/part2_when.png          when the tags arrived: tag applications over
                                            time, with the movie's ratings over time behind
                                            them.

        The figure has labeled axes and a caption naming the question it answers. Claude
        may draw and label it; the sentence in `WRITEUP.md` about what it shows is yours.

        Then two tables, each printed under its own label:

            who added each tag              the movie's heaviest taggers, how many tag
                                            applications each made, and what share of the
                                            movie's applications that is.
            how the taggers rated it        for each of the movie's top tags, how the
                                            people who applied it rated the movie, beside
                                            how everyone else rated it.

        Claude prints the tables and says what the columns are. What they show is your two
        interesting details in `WRITEUP.md`, not this script's.

    == (3) my definition ==
        Your `score` over the whole set. Write it in this file as

            score(tags_df, ratings_df, movies_df) -> DataFrame[movieId, tag, score]

        one row per movie-tag pair, higher score meaning the tag describes the movie better.
        Print its top 15 rows for your chosen movie, and the number of rows and distinct
        movies it returned over the whole set. Families you could use, none of them
        preferred: distinct users who applied the tag; a rarity weight, the count times how
        few movies carry the tag; a damped version of either; something of your own. Whatever
        you choose, `WRITEUP.md` gets what you chose, what you rejected, and why.

    == (4) cleaning ==
        Whatever cleaning your `score()` does, and its size: how many raw tag strings went
        in, how many distinct tags came out, and the five mergers that absorbed the most
        applications. If you clean nothing, print that and say why in `WRITEUP.md`.
        Merging `Sci-Fi`, `sci-fi` and `scifi` is a decision, and so is not merging them.

    == (5) scores.csv ==
        `scores.csv` in the repo root, columns `movieId,tag,score`, holding a score for every
        movie and tag the judge will be asked about. That is two sets put together:

            every movie and tag in `judge/movies.csv`, which has one row per movie and a
            `tags` column of tags joined by `|`;
            plus, for each of the ten movies in your "My ten movies" slot, every tag from
            `judge/vocabulary.txt` that appears on it, matched after stripping and
            lowercasing, which is the same rule `judge/movies.csv` used.

        The second set matters because the judge adds your ten movies to its list, and
        `agreement.py` compares exactly what the two files share: a tag you never scored is
        dropped without a number. Print how many were asked for and how many you wrote.

    == (6) the four rankings ==
        For each of the ten movies in your "My ten movies" slot, four rankings of the same tags,
        printed one after another and never in one table:

            the counts: the ten most-used tags, by how many times each was applied;
            your own order, from the `WRITEUP.md` slot you filled before seeing any data;
            the judge's order, from `judge/ratings_movies.csv`;
            your `score()`'s order.

        Print each list under its own heading, best first. `results_viewer.py` builds the same
        four lists as a page you can read. Which tag is the artifact, and what the
        disagreements mean, is your paragraph in `WRITEUP.md`.
"""

from load_data import load_all

MY_MOVIE = 7318   # The Passion of the Christ (2004), the student's Part 2 movie


def obvious_answer(ratings, tags, movies, movie_id=MY_MOVIE):
    """Section (1): every raw tag string on one movie, most-applied first."""
    title = movies.set_index("movieId").loc[movie_id, "title"]
    on_movie = tags[tags.movieId == movie_id]
    print(f"  {title} (movieId {movie_id})")
    print(f"  ratings: {(ratings.movieId == movie_id).sum():,}; "
          f"tag applications: {len(on_movie):,}; distinct raw tag strings: "
          f"{on_movie.tag.nunique():,}")
    print("  Raw tag strings, exactly as typed: 'Jesus' and 'jesus' are two rows here.")
    counts = on_movie.tag.value_counts()
    for tag, n in counts.items():
        print(f"  {n:>5}  {tag}")


def when_figure(ratings, tags, movies, movie_id=MY_MOVIE, path="figures/part2_when.png"):
    """Section (2), the figure: ratings and tag applications per month, on two panels that
    share the time axis. Two panels, not two y-axes, because the two counts differ in scale."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd

    title = movies.set_index("movieId").loc[movie_id, "title"]
    when = {}
    for name, df in (("ratings", ratings), ("tag applications", tags)):
        ts = pd.to_datetime(df.loc[df.movieId == movie_id, "timestamp"], unit="s")
        when[name] = ts
    lo = min(ts.min() for ts in when.values()).to_period("M")
    hi = max(ts.max() for ts in when.values()).to_period("M")
    months = pd.period_range(lo, hi, freq="M")
    monthly = {k: ts.dt.to_period("M").value_counts().reindex(months, fill_value=0)
               for k, ts in when.items()}

    # the printed numbers behind the figure, by calendar year
    print(f"  {title}: ratings and tag applications per year (numbers behind the figure)")
    print(f"  {'year':>6} {'ratings':>8} {'tag applications':>17}")
    yearly = {k: ts.dt.year.value_counts() for k, ts in when.items()}
    for y in range(lo.year, hi.year + 1):
        print(f"  {y:>6} {yearly['ratings'].get(y, 0):>8,} "
              f"{yearly['tag applications'].get(y, 0):>17,}")

    fig, axes = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
    x = months.to_timestamp()
    for ax, (name, color) in zip(axes, (("ratings", "#f47230"),
                                        ("tag applications", "#257de0"))):
        ax.bar(x, monthly[name].to_numpy(), width=25, color=color)
        ax.set_ylabel(f"{name}\nper month", color="#191919")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
        ax.set_axisbelow(True)
    axes[1].set_xlabel("month (timestamp of each rating or tag application)")
    fig.suptitle(f"{title}: ratings and tag applications per month", x=0.01, ha="left",
                 fontsize=12)
    fig.text(0.01, 0.005, "Question: when did this movie's tags arrive, and how does that "
             "compare with when its ratings arrived?  Source: data/ (compact MovieLens 32M).",
             fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  wrote {path}")


def who_tagged(tags, movie_id=MY_MOVIE, top=10):
    """Section (2), table 1: the movie's heaviest taggers and their share of its applications."""
    on_movie = tags[tags.movieId == movie_id]
    per_user = on_movie.groupby("userId").size().sort_values(ascending=False)
    print("  -- who added each tag --")
    print(f"  {len(on_movie):,} tag applications on this movie, by {len(per_user):,} users; "
          f"the {top} heaviest:")
    print(f"  {'userId':>8} {'applications':>12} {'share':>7} {'cumulative':>10}  "
          f"distinct tags  first four of their tags here, A to Z")
    cum = 0
    for uid, n in per_user.head(top).items():
        cum += n
        mine = on_movie[on_movie.userId == uid].tag
        sample = ", ".join(sorted(mine.unique(), key=str.lower)[:4])
        print(f"  {uid:>8} {n:>12,} {n / len(on_movie):>7.1%} {cum / len(on_movie):>10.1%}  "
              f"{mine.nunique():>13}  {sample}")


def tagger_ratings(ratings, tags, movie_id=MY_MOVIE, top=10, extra=("based on a myth",)):
    """Section (2), table 2: for each of the movie's ten most-used raw tags, the ratings this
    movie got from the people who applied that tag, beside the ratings from everyone else.
    A tagger who never rated the movie has no rating and is counted under 'taggers'."""
    on_movie = tags[tags.movieId == movie_id]
    rated = ratings[ratings.movieId == movie_id].set_index("userId").rating
    print("  -- how the taggers rated it --")
    print(f"  everyone who rated the movie: n={len(rated):,}, mean {rated.mean():.2f}")
    print(f"  {'tag':22s} {'taggers':>7} {'who rated':>9} {'mean':>5} {'median':>6}"
          f" | {'everyone else n':>15} {'mean':>5} {'median':>6}")
    rows = list(on_movie.tag.value_counts().head(top).index)
    rows += [t for t in extra if t not in rows]   # tags the student asked to see as well
    for tag in rows:
        who = set(on_movie.loc[on_movie.tag == tag, "userId"])
        mine = rated[rated.index.isin(who)]
        rest = rated[~rated.index.isin(who)]
        m = f"{mine.mean():>5.2f} {mine.median():>6.1f}" if len(mine) else f"{'-':>5} {'-':>6}"
        print(f"  {tag[:22]:22s} {len(who):>7} {len(mine):>9} {m}"
              f" | {len(rest):>15,} {rest.mean():>5.2f} {rest.median():>6.1f}")


def clean_tags(raw):
    """The student's cleaning rule, applied to a Series of raw tag strings. Returns the
    cleaned key for each string:

      1. lowercase, then delete every space and hyphen;
      2. map a plural to its singular when both forms exist among the step-1 keys, checking
         "-ies" (to "-y"), then "-es", then "-s", once per tag. A merge never feeds another.
    """
    step1 = raw.str.lower().str.replace(r"[\s\-]+", "", regex=True)
    keys = set(step1.unique())

    def singular(w):
        if w.endswith("ies") and w[:-3] + "y" in keys:
            return w[:-3] + "y"
        if w.endswith("es") and w[:-2] in keys:
            return w[:-2]
        if w.endswith("s") and w[:-1] in keys:
            return w[:-1]
        return w

    mapping = {w: singular(w) for w in keys}
    return step1.map(mapping)


def display_names(tags):
    """For each cleaned key, the raw spelling applied most often: a label only."""
    return (tags.groupby(["key", "tag"]).size().reset_index(name="n")
            .sort_values(["key", "n"], ascending=[True, False])
            .drop_duplicates("key").set_index("key")["tag"])


def score(tags_df, ratings_df, movies_df):
    """The student's score(movie, tag), over the whole set:

        distinct users who applied the cleaned tag to the movie
        / ln(1 + number of distinct movies carrying the cleaned tag)

    Single-user tags are kept; there is no minimum. Returns movieId, tag, score, where tag is
    the cleaned key, plus two helper columns (users, movies_with_tag)."""
    import numpy as np
    t = tags_df.assign(key=clean_tags(tags_df["tag"]))
    users = t.groupby(["movieId", "key"]).userId.nunique().rename("users")
    spread = t.groupby("key").movieId.nunique().rename("movies_with_tag")
    out = users.reset_index().join(spread, on="key")
    out["score"] = out["users"] / np.log1p(out["movies_with_tag"])
    return out.rename(columns={"key": "tag"})[["movieId", "tag", "score", "users",
                                               "movies_with_tag"]]


def my_definition(ratings, tags, movies, movie_id=MY_MOVIE, top=15):
    """Section (3): the top rows of score() for the chosen movie, and its size."""
    sc = score(tags, ratings, movies)
    names = display_names(tags.assign(key=clean_tags(tags["tag"])))
    mine = sc[sc.movieId == movie_id].sort_values("score", ascending=False).head(top)
    print(f"  top {top} for movieId {movie_id} (tag shown as its most-used raw spelling):")
    print(f"  {'tag':28s} {'score':>7} {'users':>6} {'movies with tag':>16}")
    for _, r in mine.iterrows():
        print(f"  {names[r.tag][:28]:28s} {r.score:>7.3f} {r.users:>6} {r.movies_with_tag:>16,}")
    print(f"  over the whole set: {len(sc):,} rows, {sc.movieId.nunique():,} distinct movies")
    return sc


def cleaning(tags):
    """Section (4): what the cleaning rule did, and its five largest mergers."""
    key = clean_tags(tags["tag"])
    t = tags.assign(key=key)
    print(f"  raw tag strings in: {tags.tag.nunique():,}; cleaned tags out: {key.nunique():,}")
    per_key = t.groupby("key").agg(applications=("tag", "size"), spellings=("tag", "nunique"))
    merged = per_key[per_key.spellings > 1]
    # applications absorbed: those not already spelled as the group's most-used raw form
    top_form = t.groupby(["key", "tag"]).size().groupby("key").max()
    merged = merged.assign(absorbed=merged.applications - top_form.reindex(merged.index))
    print(f"  cleaned tags made of 2+ raw spellings: {len(merged):,}")
    print("  the five mergers that absorbed the most applications:")
    for k, r in merged.sort_values("absorbed", ascending=False).head(5).iterrows():
        forms = t[t.key == k].tag.value_counts()
        shown = ", ".join(f"{f!r} {n:,}" for f, n in forms.head(6).items())
        more = f", +{len(forms) - 6} more" if len(forms) > 6 else ""
        print(f"    {k!r}: {r.applications:,} applications, {r.absorbed:,} absorbed; {shown}{more}")


def key_for(texts, tags):
    """The student's cleaned key for arbitrary tag text (e.g. a vocabulary tag), using the
    same plural mapping as clean_tags(), which depends on every key in the data."""
    import pandas as pd
    raw = pd.Series(list(tags["tag"].unique()) + list(texts))
    cleaned = clean_tags(raw)
    return dict(zip(raw.iloc[-len(texts):], cleaned.iloc[-len(texts):]))


def ten_movies():
    """movieIds from the "My ten movies" slot, read the way results_viewer.py reads them."""
    from results_viewer import my_movies
    return my_movies("WRITEUP.md")


def write_scores(ratings, tags, movies, path="scores.csv"):
    """Section (5): score every (movie, tag) pair the judge is asked about. The tag column
    holds the judge's spelling (stripped, lowercased); the score is the student's score()
    for that tag's cleaned key on that movie."""
    import pandas as pd
    judge_movies = pd.read_csv("judge/movies.csv", keep_default_na=False)
    wanted = [(int(r.id), t) for r in judge_movies.itertuples() for t in r.tags.split("|")]
    vocab = [v.strip() for v in open("judge/vocabulary.txt", encoding="utf-8") if v.strip()]
    vset = set(vocab)
    lowered = tags.assign(low=tags["tag"].str.strip().str.lower())
    for mid in ten_movies():
        on = set(lowered.loc[lowered.movieId == mid, "low"]) & vset
        wanted += [(mid, t) for t in sorted(on)]
    asked = pd.DataFrame(wanted, columns=["movieId", "tag"]).drop_duplicates()
    keys = key_for(sorted(asked.tag.unique()), tags)
    sc = score(tags, ratings, movies).set_index(["movieId", "tag"])["score"]
    asked["score"] = [sc.get((m, keys[t]), 0.0) for m, t in zip(asked.movieId, asked.tag)]
    asked.to_csv(path, index=False)
    shared = asked.assign(key=asked.tag.map(keys)).duplicated(["movieId", "key"], keep=False)
    print(f"  pairs asked for: {len(asked):,} ({asked.movieId.nunique()} movies); "
          f"written to {path}: {len(asked):,}")
    print(f"  pairs with no score (tag key absent on that movie, written as 0): "
          f"{(asked.score == 0).sum():,}")
    print(f"  pairs whose judge tag shares a cleaned key with another judge tag on the "
          f"same movie (so they get the same score): {shared.sum():,}")


def four_rankings(tags, movies):
    """Section (6): for each of the ten movies, four rankings printed one after another:
    the counts, the student's own order, the judge's order, and score()'s order."""
    import pandas as pd
    from agreement import my_order_lines
    titles = movies.set_index("movieId")["title"]
    mine = my_order_lines()
    judged = pd.read_csv("judge/ratings_movies.csv", keep_default_na=False)
    scored = pd.read_csv("scores.csv", keep_default_na=False)
    for mid in ten_movies():
        print(f"\n  ##### {titles.get(mid, mid)} (movieId {mid})")
        counts = tags[tags.movieId == mid].tag.value_counts().head(10)
        print("  -- the counts: ten most-used raw tags, times applied --")
        for i, (t, n) in enumerate(counts.items(), 1):
            print(f"    {i:>2}. {t} ({n})")
        print("  -- your own order (WRITEUP.md) --")
        for i, t in enumerate(mine.get(mid, []), 1):
            print(f"    {i:>2}. {t}")
        print("  -- the judge's order (judge/ratings_movies.csv), rating 1-5, ties A to Z --")
        j = judged[judged.id == mid].sort_values(["rating", "tag"], ascending=[False, True])
        for i, r in enumerate(j.itertuples(), 1):
            print(f"    {i:>2}. {r.tag} ({r.rating})")
        print("  -- your score()'s order (scores.csv), over the tags the judge rated --")
        sc = scored[scored.movieId == mid].sort_values(["score", "tag"], ascending=[False, True])
        for i, r in enumerate(sc.itertuples(), 1):
            print(f"    {i:>2}. {r.tag} ({r.score:.3f})")


def part2_tags(ratings, tags, movies, links):
    print("== (1) the obvious answer ==")
    obvious_answer(ratings, tags, movies)

    print("== (2) up close ==")
    when_figure(ratings, tags, movies)
    who_tagged(tags)
    tagger_ratings(ratings, tags)

    print("== (3) my definition ==")
    my_definition(ratings, tags, movies)

    print("== (4) cleaning ==")
    cleaning(tags)

    print("== (5) scores.csv ==")
    write_scores(ratings, tags, movies)

    print("== (6) the four rankings ==")
    four_rankings(tags, movies)


if __name__ == "__main__":
    ratings, tags, movies, links = load_all()
    part2_tags(ratings, tags, movies, links)
