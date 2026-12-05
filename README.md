# World Atlas — 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/gshop0164-commits/sweep5decmorn-news-b/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/gshop0164-commits/sweep5decmorn-news-b/reward.svg)](https://make.fun/bounty/news-image-20261205)

A stylised world map summing up Saturday 5 December 2026's world news in one
image: six numbered markers pinned to where the day's most consequential
stories happened, with a legend naming each story and its place.

The six stories, all reported on 5 December 2026:

1. **Sarov, Russia** — A blast at the nuclear weapons research centre kills
   five; officials say there is no radiation risk.
2. **Kyiv, Ukraine** — Russian strikes kill 25 and damage the German embassy
   in a fourth straight day of attacks on the capital.
3. **Gaza** — Winter rains flood displacement camps and a newborn dies of
   cold; a stabilisation force is due to deploy within 60 days.
4. **Banjul, Gambia** — Voters elect a president; President Barrow seeks a
   third term.
5. **Washington, USA** — Former Trump adviser John Bolton is jailed for six
   months for mishandling classified material.
6. **Jayapura, Papua, Indonesia** — Unrest death toll rises to 62 after the
   independence anniversary; thousands are evacuated.

## How it is made

`draw_map.py` draws `entry.png` (1024×1024) with Python PIL: a date banner, a
world map in equirectangular projection from simplified continent outlines,
numbered markers, and a legend. `main.ts` copies `entry.png` to the output
directory. See `research.md` for the sources behind each story.
