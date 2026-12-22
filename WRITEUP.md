# HW1 writeup

**Name:** Laurice Jimu
**Date:** 2026-11-13

Every placeholder below gets your answer, told to Claude or typed in here yourself. Every number
you give comes from a script in this repo; say which one. Claude may format tables and figures
here; the words are yours.

## Part 0. Predictions

Give these to Claude before any analysis runs. One sentence each, plus one sentence on why you
think so.

**(1) A movie you know well, and what its three most-used tags will be:** Creed II (2018). Three most used tags are "boxing", "Michael B. Jordan", "Creed".

**(1) Why you think so:** "boxing" because the movie is about a boxer and primarily the sport and how he navigates life in and outside of the ring. "Michael B. Jordan" because he is the main actor and a very well known popular figure. "Creed" because it's the name of the movie and part of a franchise. It's probably one of the most distinguishable things about the movie.

**(2) Out of every 100 people who rated movies here, how many ever added a tag?** I predict a low number of people actually added a tag, perhaps 21 in every 100 people ever added a tag.

**(2) Why you think so:** The reason I think so is because the website itself is designed in a way that adding a tag requires a user to scroll down past some text describing the movie which most people who would be ranking movies probably wouldn't do. The reason it's not lower than 21 though is because this dataset is coming from people who have ranked at least 20 movies so they've interacted with this site over a longer period of time and hence have explored a bit more what the site is about and probably want the maximum experience they could get out of it and so use all the features.

**(3) Can one person's tags take over a movie's tag list? Yes or no:** So actually my answer is yes, it's possible.

**(3) Why you think so:** It depends, if this person is the only one to put a tag on the movie then absolutely yes, the population size of the tags is so small that any addition means the tag is taken over. Also, yes if they are the first person to put tags and they put the first 30 tags leaving little room for other contributors to come up with tags that can describe the movie too.

## Part 1. Whose data is this?

Code: `part1_data.py`.

**My rule for cutting 32 million ratings to 5 million** (written before reading `data/make_compact.py`)**:** I would probably do a random selection of 15.6 percent of the 32 million ratings. The reason I would randomly select these is to hopefully get a representative sample of the full dataset. Also the overall picture of the data stays intact and there is lower variance since ratings are sampled independently.

**One rule I considered and rejected, and why:** What I considered and dropped was only selecting a percentage of the users then taking that small number of users' ratings, adding users until their total reached 5 million, I ended up declining this but not for a great reason, only because I thought the option I chose was better. The reason I chose not to do this is because we would lose most of the users there because what if a few users have lots of ratings, this would affect the overall diversity in taste of the movies. I also think that would mean movie coverage would fall drastically because a niche movie with say 5 ratings has a much higher chance of disappearing compared to one with 10000 ratings.

**One interesting thing from `data/README.md`:** I find that fascinating that the taggers were kept in full, that makes sense though because it allows us to play with that data more!

**How the script's rule differs from mine, and what each keeps that the other drops:** The script is different in that it's a lot more thoughtful in how it determines what stays and what goes, particularly the most popular 4,000 movies and all the taggers whereas mine is just random cut, nothing specific stays or goes. My rule keeps at least some of the niche movies that are outside the top 4,000 as well as the lighter movie raters that have less than 20 ratings whereas this one drops it. The compact script keeps almost all taggers and the majority of tag applications whereas mine is random so we might end up with just 15.6 percent of them.

**First check. Which of Claude's numbers, the different route you took, and whether it matched** (one good target: 6 tags are the literal text `NA`, which pandas drops unless told not to)**:** For my check of the 6 literal NA tag rows, I read data/tags.csv.gz using Python's gzip and csv modules and counted rows where the tag column equaled "NA" instead of using pandas read_csv. Both checks matched, 6 and 14,019 (`part1_data.py`, section (d)).

**Second check. Which of Claude's numbers, the different route you took, and whether it matched:** To check the 14,019 distinct tagging users, I just opened data/tags.csv.gz with Python's gzip, dumped every userId into a set instead of using pandas. Both checks matched, 6 and 14,019 (`part1_data.py`, section (d)).

## Part 2. What tags best describe a movie?

Code: `part2_tags.py`.

**My movie, and why I picked it:** The Passion of the Christ (2004), movieId 7318. I picked it because it's the only movie that's almost made me cry. It depicts beautifully what Jesus did for all of us and I think everyone, believer or not, should watch it at least once.

**Its most misleading tag in the count-ordered list, and why it misleads:** "based on a myth" is misleading only because historians agree that the four Gospels (which depict the life of Jesus and from which this movie is based on) are ancient faith-based biographies rooted in real historical events about Jesus's life and crucifixion.

**What I learned about how MovieLens collects ratings and tags, from rating and tagging my movie myself (about 100 words):** I think the tags were kind of hidden. I had to scroll to get there. Overall the site is very buggy and overall the user experience is pretty bad. Putting a rating was pretty simple, it was suspicious that they thought i would rate it a 3 star just based off one question of me distributing 3 points among 6 genres/ and that was placed right under the stars for me to vote, which made me feel a bit prepersuaded.

### Up close

One sentence on the figure written before you saw it and one after. The two tables are where the
details below come from. Say which script made them.

**The figure, when the tags and the ratings arrived. What I expected:** I expect the bulk of the tags to come in the short years following the release with the numbers tapering off as time goes.
**The figure, what it shows:** It shows exactly what I said it would be, the ratings start off really high and taper off as years go, but around 2015 there was a sudden uptick of ratings up to more than the 134 in the opening year, then it tapered off again save for 2020. The figures show that around the ten year mark there was a renaissance of ratings for the movie and this also happened around covid albeit less emphatically. Tag applications arrive in uneven bursts—peaking at 58 in 2020 alongside big years like 2013 (57), 2016 (54), and 2023 (48), with zero tags in years like 2004–2005, 2012, 2014, and 2022.

**Two interesting details I learned up close that the counts did not show:** I noticed that the top 10 taggers account for over 40% of the tags on this movie, and each heavy tagger uses lots of different tags here instead of just repeating the same one. Secondly, Raw tag counts don't tell you how taggers felt about the movie, so it stood out that people who applied tags like overrated or based on a myth rated it lower than everyone else (even with small group sizes that can move an average easily). (tables from `part2_tags.py`, section (2))

**Anything up close that contradicted something I had already written down. Which one, what the data showed, and what you now think. Or "nothing yet":** Earlier I expected the bulk of the tags to show up right after the movie came out, but the yearly table from part2_tags.py showed 0 tag applications in 2004 and 2005 and big bursts later in years like 2009, 2013, 2015–2016, 2018, 2020, and 2023. Now I think tag activity is much more bursty and delayed than early movie ratings, which also fits my Part 0 idea that a small number of taggers or quiet vs. busy periods can shape what ends up on a movie.

### My definition

**My `score(movie, tag)`** (one or two sentences, precise enough that a classmate could code it)**:** For a given movie and tag, first clean tags by lowercasing, deleting spaces and hyphens, and mapping plural forms to their singular (-ies from -y, then -es, then -s, without chaining) when both forms exist. Then score(movie, tag) is the number of distinct users who applied that cleaned tag to movie divided by log(1 + number of distinct movies carrying that tag), keeping single-user tags in with no minimum-user cutoff.

**One definition I considered and rejected, and why:** I rejected dividing by the raw number of movies that have a tag instead of using a log scale because dividing straight by the movie count punishes common tags too hard once they show up on lots of movies, which pushes widely agreed-upon tags down and lets tiny, niche tags on just one movie look more important. Using a log scale still gives more credit to tags that are rarer across the dataset, while softening the penalty so common tags aren't wiped out.

**Which tags I merged as the same tag, which I kept apart, and why:** I merged tags that matched after lowercasing, dropping spaces and hyphens, and pairing up existing singular/plural forms (-ies from -y, -es, and -s with no chaining), like sci-fi with scifi and sci fi, and jesus christ with Jesus Christ. I kept different terms apart—like jesus vs. Jesus Christ, Christianity vs. christian, and based on biblical story vs. based on a myth because they mean different things or capture different angles, and I skipped fuzzy typo merges so unrelated words like boring and boxing wouldn't get lumped together.

**Why my definition, in about 150 words. Name one thing it gains and one thing it loses:**

I went with this because it is simple, counts distinct users instead of letting one heavy tagger dominate, and still rewards tags that are specific to a movie without crushing tags that show up on lots of other movies. For The Passion of the Christ, it gains a clean top spot for tags a lot of people agreed on, like jesus (49 users) and Jesus Christ (21 users), while keeping broad tags like Christianity (27 users, 91 movies) and religion (27 users, 191 movies) kinda competitive. What it loses is keeping small, one-movie tags out of the top 15. (numbers from `part2_tags.py`, section (3))

### The judge

The two slots below are read by scripts, so write them as bare lines: one item to a line, the
movieId first, no bullets and no numbering. A movie line looks like `296, Pulp Fiction (1994)`.
An order line looks like `296: nonlinear, hit men, dark comedy, ...`, the tags best first.

**My ten movies:**

7318, Passion of the Christ, The (2004)
88125, Harry Potter and the Deathly Hallows: Part 2 (2011)
207313, Knives Out (2019)
60072, Wanted (2008)
8533, Notebook, The (2004)
1721, Titanic (1997)
146656, Creed (2015)
122906, Black Panther (2017)
49530, Blood Diamond (2006)
6383, 2 Fast 2 Furious (Fast and the Furious 2, The) (2003)

**My own order of the ten most-used tags, written before looking at any data: my movie from step 1, then my nine others from step 4:**

7318: Jesus Christ, Jesus, Christianity, Biblical, brutal, violent, religion, Mel Gibson, torture, Overrated
88125: Harry Potter, magic, epic, Daniel Radcliffe, Emma Watson, Alan Rickman, fantasy, based on a book, atmospheric, great cinematography
207313: detective, plot twist, mystery, dark comedy, murder mystery, deception, unpredictable ending, clever script, whodunnit, black comedy
60072: Angelina Jolie, assassin, action, brutal violence, Morgan Freeman, assassin-in-training, James McAvoy, plot twist, stylish, gun fu
8533: romance, romantic, sentimental, Ryan Gosling, Rachel McAdams, sad, great ending, riddled with cliché, predictable, beautiful scenery
1721: love story, romance, Leonardo DiCaprio, true story, drama, Kate Winslet, bittersweet, disaster, historical, atmospheric
146656: Michael B. Jordan, boxing, Rocky, Sylvester Stallone, Tessa Thompson, fighting, sports, finding your identity, Philadelphia, Hip Hop
122906: Africa, great villain, strong female characters, diverse cast, Marvel, MCU, great costumes, social commentary, superhero, predictable
49530: Civil War, Africa, journalism, Jennifer Connelly, Leonardo DiCaprio, smuggling, action, war, corruption, slavery
6383: Paul Walker, Cars, cars, Eva Mendes, street race, not as good as the first, crappy sequel, tuning, miami, dumb

**One criterion I considered for the judge and rejected, and why** (the one I used is in `judge/criterion.md`)**:** I thought about judging tags by viewer ratings or sentiment, but dropped it since liking a movie isn't the same as describing what it's about and the judge doesn't see rating stats anyway. Sticking to how well a tag fits the film keeps things independent and separates opinion from description.

**Agreement. The number `agreement.py` gives for your `score()`, for popularity and for your own order, and which of the three came closest to the judge:** 3.38 for own order, 2.99 for score and 2.95 for popularity. My own order was surprisingly the closest. (numbers from `agreement.py`)

**How the judge skill is built: the files it is made of and what each one does (about 150 words):**

The skill starts at .claude/skills/judge/SKILL.md, which names the judge command, gives a trigger description, and points to judge/README.md as the place with all the details about the skill. The system prompt in system.md tells the judge to apply criterion as written even where it would rate differently itself. Criterion is where my individual way of judging is installed. The inputs live in movies.csv. Lastly, judge.py wires the loop together.

**What happens when I run `/judge`, from the first check to the CSV (about 150 words):**

Running /judge checks my files and custom criterion, Blindly asks Claude for 1–5 tag ratings on each movie (plus my ten, retrying any missing ones once), and saves the results to a CSV and log.

**Why a skill: what a skill like this gives you that a script or a prompt alone does not, and where you would use one next (about 100 words):**

A skill tells Claude when to step in and sets the ground rules e.g when to run, not to re-run and waste credits, and what it can or can't say afterward. These are things a script by itself doesn't manage and a prompt alone doesn't carry over. I'd use one next for the people-tags part of this project, or any routine check where I want the same habits every time.

### The viewer and the disagreements

**One thing `movie_results.html` showed me that was useful, and one thing about it that got in my way:** What got in the way was all the individual tags being listed like this, it made this doc unnecessarily long and tedious to scroll through. What was useful was understanding exactly how each of the rankings came out. It was fascinating to see just how different each came out. More analysis of the deviation etc would have been helpful.

Then three improvements. For each: what the page would not let you see, what you had Claude
change, and what the changed page shows that the first draft did not.

**Improvement 1:** What got in the way was all the individual tags being listed like this, it made this doc unnecessarily long and tedious to scroll through. It should make the table with the tags expandable and collapsible. Now it shows a nice little arrow where you can click and it expands all the tags, pretty neat.

**Improvement 2:** Let's have the 4 lists side by side in one table instead of having all that whitespace to the right. Now it shows a table with each movie tags's lists depending on the method, making it easier to glance through.

**Improvement 3:** More analysis of the deviation etc would have been helpful. Update the results viewer so it keeps the four rankings side by side in one table and adds a comparison section on top that starts with a short overall summary across the viewed movies (noting coverage, ties, any missing manual rankings, and the top five tags overall), compares counts, my own order, and my score() against the judge—plus a quick note on score() versus my own order—using top-five overlap, rank correlation, mean rank gap, and rank gaps, and includes both a set-wide biggest-disagreements table (with a gap column) and a quick per-movie disagreement view next to the table so I can easily spot where my formula is actually helping or missing. It shows whether score actually beats counts against the judge, importantly, how ties and missing manual orders skew the averages, also which tags dominate the top five overall and which exact movies and tags have the biggest rank blowouts instead of leaving us to eyeball raw lists.

Then the three disagreements. A disagreement is a movie and a tag where your `score()` and the
judge are furthest apart. For each: the movie and the tag, where your `score()` put it and where
the judge put it, and what you think accounts for the gap.

**Disagreement 1:** Black Panther, racism, score ranked it 5th whilst judge gave it 35th, judge said it gets a 1 on a scale of 1 to 5 on how well the tag fits, score said 4.825. The gap is because score boosted a rare, heavily weighted tag that stood out mathematically. I think the gap is because dividing distinct users by the log of movie count let a tag with strong user backing and a modest log denominator climb high, whereas my criterion penalizes evaluative or vague-reaction phrasing in favor of core plot, theme, setting, or defining cast presence. (numbers from `results_viewer.py`, `movie_results.html` set-wide disagreements table; score() inputs for this pair: 25 distinct users on Black Panther, 177 of 3,999 tagged movies carry the tag, from `part2_tags.py` score())

**Disagreement 2:** Knives Out, good dialogue: score() ranked it 5th whilst the judge gave it 33rd, rating it a 1 on a 1-to-5 scale for fit, while score() gave it 11.821; the gap is because score() boosted a tag that stood out mathematically under my formula, whereas the judge shut it down against my criterion. (numbers from `results_viewer.py`, `movie_results.html` set-wide disagreements table; score() inputs for this pair: 48 distinct users on Knives Out, 57 of 3,999 tagged movies carry the tag, from `part2_tags.py` score())

**Disagreement 3:** Passion of the Christ, The (2004), violence: score() ranked it 24th whilst the judge gave it 4th, rating it a 5 on a 1-to-5 scale for fit, while score() gave it 0.149; the gap is because score() suppressed a core, heavily rated tag under a low score while the judge kept it near the top. (numbers from `results_viewer.py`, `movie_results.html` set-wide disagreements table; score() inputs for this pair: 1 distinct user on The Passion of the Christ, 822 of 3,999 tagged movies carry the tag, from `part2_tags.py` score())

**One other high-level pattern in the results, and what you think is behind it:** From what i see, across the board raw counts actually beat score() a little against the judge on average (0.33 correlation vs. 0.28, and a slightly smaller gap), which is weird since score() is supposed to be the upgrade. I think it's mostly because dividing by the log of movie count lets niche or reaction-style tags (like nudity (topless) or good dialogue) shoot up, while the judge gives out so many ties (323 out of 356 tags) that simple counts end up looking closer than they really are. (numbers from `results_viewer.py`, `movie_results.html` comparison section)

## Predictions revisited

**Which of my three predictions were wrong, and what I make of each miss:** I can't comment on number 1 bc of the lack of data, but for 2 and 3. (2) was wrong, way more people in the compact set tagged than I guessed, mostly because the dataset kept all eligible taggers and only sampled non-taggers, whereas the full data is actually way lower than my guess. (3) isn't really a miss yet, just unproven, heavy taggers clearly dominate overall and a small group can take a big slice of one movie, though one person hasn't actually taken over a single movie's list in what we've checked. (numbers from `part1_data.py`, section (b), `data/README.md`, and `part2_tags.py`, section (2))

## Part 3. What tags best describe a user?

Code: `part3_users.py`.

The slot below is read by a script, so write it as bare lines: one rating to a line, no bullets
and no numbering, the movieId first and the rating last, as in `296, Pulp Fiction (1994), 4.5`.

**My 20 ratings:**

4896, Harry Potter and the Sorcerer's Stone (a.k.a. Harry Potter and the Philosopher's Stone) (2001), 4.0
7318, Passion of the Christ, The (2004), 5.0
88125, Harry Potter and the Deathly Hallows: Part 2 (2011), 4.5
207313, Knives Out (2019), 4.0
60072, Wanted (2008), 3.5
8533, Notebook, The (2004), 3.0
1721, Titanic (1997), 4.0
146656, Creed (2015), 4.0
122906, Black Panther (2017), 4.0
49530, Blood Diamond (2006), 5.0
6383, 2 Fast 2 Furious (Fast and the Furious 2, The) (2003), 2.0
79132, Inception (2010), 3.5
5816, Harry Potter and the Chamber of Secrets (2002), 4.0
8368, Harry Potter and the Prisoner of Azkaban (2004), 3.0
40815, Harry Potter and the Goblet of Fire (2005), 3.0
54001, Harry Potter and the Order of the Phoenix (2007), 4.0
69844, Harry Potter and the Half-Blood Prince (2009), 4.5
81834, Harry Potter and the Deathly Hallows: Part 1 (2010), 5.0
86911, Hangover Part II, The (2011), 3.0
102686, Hangover Part III, The (2013), 4.0

**My `score(user, tag)`, in a sentence, and why I started there (about 100 words):**

score(user, tag) is a user's average rating across their rated movies that carry that cleaned tag (3+ distinct users), keeping only tags on at least 2 of those movies. I started there because it's the cleanest baseline: Part 2 cleaning plus a 3-user floor cuts single-tagger noise, and the 2-movie cutoff stops one lucky rating from winning.

**What my score says about me: my top ten tags, and whether they describe my taste (about 100 words):**

Way more cast/crew-heavy than I expected—no fantasy, adventure, epic, or good storyline at all. It's basically a Harry Potter crew bubble (davidyates, helenabonhamcarter, tomfelton, alexandredesplat, london) plus a few 2-movie overlaps (violent, africa, lovestory, orphan, sacrifice). Kinda fits my taste, just super narrow because tiny 2–4 movie counts let high ratings dominate. (top ten from version 1 of score(), kept as `score_v1()` in `part3_users.py`; section (2) now prints version 3)

**What my user viewer shows and why I chose that (about 100 words):**

My viewer shows me plus the 9 heaviest raters in the dataset, each with their top 10 tags (score and movie count) and top 5 rated films (highest rating, then most dataset ratings to break ties). I picked heavy raters so there's actual tag overlap instead of dead ends. Showing scores next to movie counts exposes tiny-sample flukes (like 5.00 on 2 movies), and ranking high films by popularity gives a quick sanity check on whether someone's taste is mainstream or weird. (`user_results.py`, `user_results.html`)

**What I put in the description column for a person, and why (about 150 words):**

Each person's description uses only their rating count and top 5 rated movies (with ratings, using the viewer's tie-break rule). It keeps hidden raw scores out of the prompt and stops the judge from echoing score(). (`part3_users.py`, section (3), `judge/users.csv`)

**My criterion for people: what it asks the judge to do that the movie criterion did not (about 60 words):**

The people criterion asks the judge to weigh consistency across multiple movies, real contrast against usual favorites, and what separates a person's taste from everyone else's. The movie criterion only checks whether a tag fits one film's premise, themes, or major cast.

**The user-tag pairs I chose to judge, how many, and why those (about 100 words):**

210 user-tag pairs across 6 people (me plus the 5 heaviest raters), with 35 tags each—15 top, 10 mid, and 10 low from the 300-tag vocabulary. Sampling across tiers stress-tests the judge on obvious favorites, middle tags, and mismatches while staying inside the budget. (`part3_users.py`, section (3), `judge/users.csv`, `judge/users_picks.csv`)

**Improvement 1: what I changed in the scoring function, what the judge and the viewer showed before and after (about 150 words):**

I would shrink tiny movie counts. Use K = 5 and the person's own average rating as the prior. Yeah, it worked on my top ten rupertgrint (6) and dark (6) broke in, and london dropped from 5.00 to 4.18 but the judge numbers are a mixed bag. top got closer (diff 1.28 to 1.08), while low got worse (2.54 to 2.73, diff 1.32 to 1.51) because pulling low tags up toward my average pushes them further from the judge's 1.22. Total big misses even ticked up 103 to 104. (numbers from `part3_users.py`, sections (2) and (4), before and after; viewer `user_results.py`)

**Improvement 2: the same (about 150 words):**

Give tags with fewer movies a small penalty so 2-movie flukes drop and tags with more movies rise. About 0.5 points lower (around 3.5 vs 4.0), shrinking smoothly as the movie count grows and no hard cutoff. 1.5 / movies (1/movies). Fades fast enough that heavy raters' high-count tags don't get dragged down much, while still knocking out the 2-movie flukes. Yooo, it actually worked—my whole top ten is 4+ movies now (rupertgrint, basedonabook, magic, all that), and big misses dropped from 104 to 89. top is still way above the judge. (numbers from `part3_users.py`, sections (2) and (4), before and after; viewer `user_results.py`)

## Part 4. Working with Claude

Give these to Claude the way you gave it the rest. Graded on the catch and the candor, not on
making Claude look good or bad.

**A moment where Claude was wrong or overconfident, how you caught it, and where it
happened. Name the part and the step, so the moment can be found:** In session 4a573503 (Part 2, step 5, right after the judge run), Claude assumed I'd already weighed a rejected criterion and had to admit I hadn't after I asked, "when did I make this decision for the judge?"

**One call where you overrode Claude, and why:** In Part 2, step 6, I kept my raw-counts-vs-score() pattern claim as written despite Claude flagging the overlap column and movie counts. Because the numbers on the page still backed what I saw.

**What you would hand to Claude sooner next time:** More concise answers hahah, I didn't enjoy having to clarify things when I said generic things.

**Did Claude name the misleading tag in Part 2 step 1 before you did? What happened:** based on a myth for passion of christ. I named it first.

**The figure. Would asking Claude "what does this show?" have produced your sentence, and what
would have been missing from it:** No—it would've just recited the counts, missing the "renaissance" and COVID framing.

**Hours spent:** Roughly 10 hours, over a period of a month.

**Anyone who helped you, or "no one":** No one.
