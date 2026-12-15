hn_who_is_hiring_monthly.csv: one row per monthly 'ask hn: who is hiring?' thread (author whoishiring), apr 2011-dec 2026,
  via hn algolia api (hn.algolia.com/api/v1: search_by_date?tags=story,author_whoishiring, then tags=comment,story_<id>).
  only top-level comments (parent_id = story id) count as job posts. 2011-12 thread excluded (broken), 2015-04/05 missing.
  columns: job_posts, mention_junior, mention_senior, state_years (post gives a number of years of experience),
  junior_and_2plus_years, mention_remote, median_min_years, min_years_5plus. regex, case-insensitive:
  junior = \b(junior|jr\.?|entry[- ]level|new[- ]grads?|recent[- ]grads?|early[- ]career)\b
  senior = \b(senior|sr\.|staff engineer|principal engineer|staff software)\b
  years = 1-25 before 'years ... experience' or after 'experience ... '; minimum per post. downloaded 14 dec 2026.
indeed_hiring_lab_context.csv: figures quoted from indeed hiring lab posts (urls in the file), not computed by us.
france_travail_paris_2026-12-15.csv: candidat.francetravail.fr/offres/recherche, lieux=75D, offers posted on france travail only
  (partner sites excluded), read 15 dec 2026. counts from the search filters: experience (moins de 1 an / 1 a 3 ans / plus de 3 ans;
  the rest is 'non renseignee'), by qualification (cadre 9 / non cadre 0) and by domaine professionnel. snapshot of open offers.
