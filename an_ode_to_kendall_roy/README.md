# an ode to kendall roy

Who does Reddit talk about after each episode of *Succession*, and with what words? An Instagram post series by **data4dummiess**.

**Data**
- 550,700 comments on r/SuccessionTV, posted in the 48 hours after each of the 39 episodes (2018–2023). They come from the Reddit archive at [Arctic Shift](https://arctic-shift.photon-reddit.com), queried one hour at a time.
- 288 articles from The Guardian tagged *Succession* (2018–2026), from the [Guardian Open Platform API](https://open-platform.theguardian.com).
- Episode list and US air dates from Wikipedia.

**Method**
1. Find the characters each comment names, by first name or nickname: Kendall (ken, kenny, kendo), Logan, Shiv, Roman, Tom, Greg and Connor.
2. Split the comments into sentences and keep the 264,826 sentences that name exactly one character.
3. Score each sentence with VADER, a sentiment dictionary for social media text. Net tone is the % of positive sentences minus the % of negative ones.
4. Find the words that are typical of Kendall, compared with the other characters, using log-odds with an informative Dirichlet prior.
5. Repeat the tone analysis on the Guardian articles, and on the comments that mention Jeremy Strong.

**Findings**
- Kendall is the most talked-about character: he is named in 14.3% of comments. Logan and Shiv follow at 11.5% each.
- Kendall's share peaks when his story does: the vote, the accident, the press conference, *The Disruption* and the finale.
- The words around him are about the accident, addiction and the people close to him. His net tone is low (+2.6 on Reddit, +1.9 in the Guardian), while Connor's is high (+18.9).
- Comments that mention Jeremy Strong stay positive, but less so each season: +0.66, +0.55, +0.40, then +0.35.

**Caveats**
- Tone measures the mood of the words, not affection. A tragic storyline reads as negative, and sarcasm fools the dictionary.
- Nickname matching is imperfect.

**Files**
- `scripts/01_episodes.py`: the episode list.
- `scripts/02_reddit.py`: downloads the comments.
- `scripts/03_guardian.py`: needs your own API key, stored outside the repo.
- `scripts/04_analysis.py`: tone and word analysis.
- `scripts/05_posts.py`: draws the posts.
- `agg_*.csv`: aggregated results.
- `posts_4x5/`, `posts_1x1/`: the images.

Raw comments and article texts are not included.
