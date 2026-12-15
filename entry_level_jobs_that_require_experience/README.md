# entry-level jobs that require experience

Is "entry level, 3+ years of experience required" real? We read every monthly Hacker News "Ask HN: Who is hiring?" thread from April 2011 to December 2026 (185 threads, 93,719 job posts) and counted which posts mention senior roles, junior/entry-level roles and how many years of experience they ask for. Indeed Hiring Lab figures are quoted as context, and a snapshot of job offers in Paris from France Travail (France's public employment service) checks it outside tech.

Key findings: the share of job posts that mention a senior role went from 8% (2011) to 42% (2026), while junior/entry-level mentions stayed at about 4%, so there are now 12 senior mentions for every junior one (3 in 2011). Among posts that state a number of years, the minimum was 5+ years in 29% of cases in 2012–2022 and in 60% in 2023–2026. Job posts fell from 10,283 (2021) to 3,344 (2026). Indeed sees the same tilt: 69% of US software postings were senior and 4.5% entry level in early 2026.

Paris (France Travail, open offers on 15 Dec 2026, read from the counts in its public search filters): of 2,228 offers that state the experience wanted, 9% ask for less than a year, 62% for 1–3 years and 29% for more than 3 years; for managerial (cadre) jobs it's 3% / 43% / 54%, and in IT and telecom 72% ask for more than 3 years. This is a single snapshot, not a trend.

Caveats: this is a word count, not a reading of each post; Hacker News leans to US tech startups; only ~5% of posts state a number of years. In Indeed's data the share of tech postings asking 0–1 years did not fall (17% → 18%, 2022–2025); what grew was the 5+ group.

Run: `python 02_analysis.py` → `python 03_posts.py`. Monthly counts are in `data/` (downloaded on 14 Dec 2026). Details in Spanish in `LEEME.md`.
