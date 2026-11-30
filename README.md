# Sunday 29 November 2026 — the world in one image

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jonecode01-rgb/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jonecode01-rgb/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Built for make.fun's [Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129) bounty. Referral code: 2btztaza.

The image is one dense broadsheet for Sunday 29 November 2026, with
**40 stories across 12 regions**. Each story was checked the same day
against reporting from Reuters, AP, AFP, BBC, Al Jazeera, The Hindu,
SCMP, Korea Herald, Focus Taiwan, Haaretz, Times of Israel, Gulf News,
TechCrunch, CNA, SWI swissinfo, Le Monde, TSN, The Rio Times, Nation
Africa, CoinDesk or EconoTimes.

## What is on the page

- **Three lead stories, each drawn as a flat vector scene.** Spain
  votes right and Sánchez concedes after eight years; two tankers
  strike mines in the Strait of Hormuz while US forces destroy an
  Iranian mine-laying drone boat; Shenzhou-23 undocks from Tiangong
  and starts home carrying the first Pakistani astronaut to visit
  China's station.
- **Eleven more stories with hand-drawn glyphs.** Russian strikes
  kill at least 6 in Ukraine and Russia; Swiss voters loosen
  arms-export rules; a cyberattack keeps the UK welfare department
  mostly offline; Israel approves a Gaza stabilisation force;
  Taiwan's final local results come out (KMT 11, DPP 10); Takaichi's
  disapproval reaches a record 45%; Prabowo alleges a treason plot
  to kill him; US stocks close their best week in over a year;
  SpaceX launches Cygnus XL to the ISS; Anthropic denies Claude
  sabotaged research; and Carney fast-tracks an Arctic highway plan.
- **Twenty-six further stories** under "ALSO ON". A dotted world map
  with numbered pins and a two-column key, a "THE DAY IN NUMBERS"
  strip, a UTC timeline, a certainty tag on every story (CONFIRMED /
  OFFICIAL / REPORTED / CLAIM / ONGOING), and a footer naming every
  source.
- **A DATE CHECK strip** lists the near-miss stories from other days
  that were kept out on purpose: Sánchez quitting as party leader
  (Mon 30 Nov), Duterte pleading at the ICC (Mon 30 Nov), the
  Shenzhou-23 capsule landing (Mon 30 Nov), Palmeiras winning the
  Libertadores (Sat 28 Nov), the LA 5.0 quake main shock (Sat 28
  Nov), Beach Boys' Mike Love dying (Sat 28 Nov), Macy's 100th
  parade, storm-delayed (Sat 28 Nov), and the US stocks' Friday
  close, which is a 27 Nov market rather than a 29 Nov one.

## How it was drawn

`render.py` draws the whole broadsheet with PIL — no image model,
no photographs. The layout, the three flat hero scenes, the small
story glyphs and the dotted world map (built from public-domain
Natural Earth country outlines) are all code. `main.ts` reads the
rendered `entry.png` and writes it to the output directory, and two
runs write identical bytes.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`entry.png` is 1024x1024, 228,464 bytes, sha256
`8a369ea19b93f733889be4bd9b78f1473fef339f5a65782350bd1b4e5a088ac2`.

## Licence

MIT — see LICENSE.
