# The world on Sunday 29 November 2026, in one image

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jonecode01-rgb/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jonecode01-rgb/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

An entry for make.fun's [Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129) bounty. Referral code: 2btztaza.

One dense, code-drawn broadsheet for Sunday 29 November 2026:
**40 stories from 12 regions**, every one checked against reporting
from Reuters, AP, AFP, BBC, Al Jazeera, The Hindu, SCMP, Korea Herald,
Focus Taiwan, Haaretz, Times of Israel, Gulf News, TechCrunch, CNA,
SWI swissinfo, Le Monde, TSN, The Rio Times, Nation Africa, CoinDesk
or EconoTimes.

## Inside the image

- **3 hero stories**, each with its own flat vector scene: Spain
  voting right and Sánchez conceding after eight years; two tankers
  hitting mines in the Strait of Hormuz as US forces destroy an
  Iranian mine-laying drone boat; Shenzhou-23 undocking from Tiangong
  to begin its flight home with the first Pakistani astronaut to visit
  China's station.
- **11 secondary stories** with hand-drawn glyphs: Russian strikes
  killing at least 6 in Ukraine and Russia; Swiss voters loosening
  arms-export rules; the UK welfare department hit by a cyberattack;
  Israel approving a Gaza stabilisation force; Taiwan's final local
  results (KMT 11, DPP 10); Takaichi's disapproval hitting a record
  45%; Prabowo alleging a treason plot to kill him; US stocks ending
  their best week in over a year; SpaceX launching Cygnus XL to the
  ISS; Anthropic denying its Claude sabotaged research; and Carney
  fast-tracking an Arctic highway plan.
- **26 further stories** under "ALSO ON", plus a dotted world map
  with numbered pins and a two-column key, a "THE DAY IN NUMBERS"
  stat strip, a UTC timeline, a certainty tag on every story
  (CONFIRMED / OFFICIAL / REPORTED / CLAIM / ONGOING), and a footer
  listing every source.
- A **DATE CHECK** strip naming the near-miss stories from other
  days that were deliberately left out: Sánchez quitting as party
  leader (Mon 30 Nov), Duterte pleading at the ICC (Mon 30 Nov),
  the Shenzhou-23 capsule landing (Mon 30 Nov), Palmeiras winning
  the Libertadores (Sat 28 Nov), the LA 5.0 quake main shock
  (Sat 28 Nov), Beach Boys' Mike Love dying (Sat 28 Nov), Macy's
  100th parade, storm-delayed (Sat 28 Nov), and the US stocks'
  Friday close, which is a 27 Nov market, not a 29 Nov one.

## How it was made

`render.py` draws the whole broadsheet with PIL — no image model,
no photographs. The layout, the three flat hero scenes, the small
story glyphs and the dotted world map (built from public-domain
Natural Earth country outlines) are all code. `main.ts` copies the
rendered `entry.png` to the output directory, and two runs write
identical bytes.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`entry.png` is 1024x1024, 227,502 bytes, sha256
`5a04dfe55f06c5386870cfe5fcbdb02cd8e01fa87022eb7a09d34063f11b1210`.

## Licence

MIT — see LICENSE.
