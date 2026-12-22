"""User viewer: the tags score(user, tag) gives ten users, for the student to review.

    uv run python user_results.py            # writes user_results.html
    uv run python user_results.py --text     # the same content as plain text

The student's design (Part 3, step 3):

  * Users: the student (userId 999999, read from the "My 20 ratings" slot) plus the nine
    users with the most ratings in this dataset, ties broken by lowest userId.
  * Per user: their userId, their top 10 tags under score(user, tag) with the score and how
    many of their movies carry the tag, and a note on what they rated high.
  * "Rated high": their top 5 films, highest rating first, then the movie with the most
    ratings in the dataset first; any tie left after that goes to the lower movieId.

Tags within a user are ordered by score, then by how many of their movies carry the tag,
then alphabetically, the same order `part3_users.py` prints.
"""

import argparse
import html
from pathlib import Path

import pandas as pd

from load_data import load_all
from part3_users import ME, add_me, read_my_ratings, score

REPO = Path(__file__).resolve().parent
N_OTHERS = 9    # heaviest raters shown besides the student
N_TAGS = 10     # top tags per user
N_FILMS = 5     # films in the "rated high" note

CSS = """body { font-family: Helvetica, Arial, sans-serif; margin: 20px; }
table { border-collapse: collapse; margin-bottom: 12px; }
th, td { border: 1px solid #999999; padding: 4px 8px; text-align: left; }
.user { display: flex; flex-wrap: wrap; gap: 24px; align-items: flex-start; }
.note { color: #555555; font-size: 0.9em; max-width: 900px; }"""


def pick_users(ratings):
    """The student, then the N_OTHERS users with the most ratings (ties: lowest userId)."""
    n = ratings[ratings.userId != ME].groupby("userId").size().rename("n").reset_index()
    heavy = n.sort_values(["n", "userId"], ascending=[False, True]).head(N_OTHERS)
    return [ME] + list(heavy.userId)


def build(ratings, tags, movies):
    users = pick_users(ratings)
    sc = score(ratings, tags, movies, users=users)
    titles = movies.set_index("movieId")["title"]
    popularity = ratings.groupby("movieId").size()
    out = []
    for u in users:
        mine = ratings[ratings.userId == u]
        top = (sc[sc.userId == u]
               .sort_values(["score", "movies", "tag"], ascending=[False, False, True])
               .head(N_TAGS))
        films = (mine.assign(pop=mine.movieId.map(popularity))
                 .sort_values(["rating", "pop", "movieId"], ascending=[False, False, True])
                 .head(N_FILMS))
        out.append({
            "user": u,
            "label": "you" if u == ME else "heavy rater",
            "n_ratings": len(mine),
            "n_tags": int((sc.userId == u).sum()),
            "tags": [(r.tag, "%.2f" % r.score, r.movies) for r in top.itertuples()],
            "films": [(titles.get(r.movieId, r.movieId), "%.1f" % r.rating,
                       "{:,}".format(int(r.pop))) for r in films.itertuples()],
        })
    return out


def table_html(headers, rows):
    head = "".join("<th>%s</th>" % html.escape(h) for h in headers)
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % html.escape(str(c)) for c in row)
                   for row in rows)
    return "<table><tr>%s</tr>%s</table>" % (head, body)


def render(users):
    body = ["<h1>User viewer</h1>",
            '<p class="note">You plus the %d users with the most ratings in this dataset. '
            "Tags are cleaned keys (Part 2's rule), so spaces are gone. score(user, tag): the "
            "user's average rating over their rated movies that carry the tag (3+ distinct "
            "users applied it), kept when 2+ of their movies carry it.</p>" % N_OTHERS]
    for u in users:
        body += ["<h2>userId %d (%s): %s ratings, %s tags scored</h2>"
                 % (u["user"], u["label"], "{:,}".format(u["n_ratings"]),
                    "{:,}".format(u["n_tags"])),
                 '<div class="user"><div><h3>Top %d tags</h3>%s</div>' % (
                     N_TAGS, table_html(["Tag", "score", "Their movies carrying it"],
                                        u["tags"])),
                 "<div><h3>Rated high: top %d films</h3>%s</div></div>" % (
                     N_FILMS, table_html(["Film", "Their rating", "Ratings in dataset"],
                                         u["films"]))]
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            "<title>User viewer</title>\n<style>\n%s\n</style>\n</head>\n<body>\n%s\n"
            "</body>\n</html>\n" % (CSS, "\n".join(body)))


def render_text(users):
    out = []
    for u in users:
        out.append("userId %d (%s): %s ratings, %s tags scored"
                   % (u["user"], u["label"], "{:,}".format(u["n_ratings"]),
                      "{:,}".format(u["n_tags"])))
        out.append("  top tags:")
        out += ["    %-28s %5s  %s movies" % t for t in u["tags"]]
        out.append("  rated high:")
        out += ["    %s  %s  (%s ratings)" % f for f in u["films"]]
        out.append("")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="The tags score(user, tag) gives ten users.")
    parser.add_argument("--out", default=str(REPO / "user_results.html"))
    parser.add_argument("--text", action="store_true")
    args = parser.parse_args()
    ratings, tags, movies, _ = load_all()
    mine, _ = read_my_ratings()
    users = build(add_me(ratings, mine), tags, movies)
    if args.text:
        print(render_text(users))
        return
    Path(args.out).write_text(render(users), encoding="utf-8")
    print("wrote %s" % args.out)


if __name__ == "__main__":
    main()
