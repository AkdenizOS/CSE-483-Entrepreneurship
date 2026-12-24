# CSE 483 — Entrepreneurship

Akdeniz University · Computer Engineering (English) · Semester 7

**An open study archive for this course.** A week-by-week plan built from the
official syllabus, plus KOSGEB exam material collected by a previous student.

The course builds toward one thing: **a business plan**. Weeks 1-7 are groundwork,
weeks 8-11 are the plan's four sections written one at a time, week 12 is the
business model, weeks 13-14 are cases.

## Grading

| Component | Count | Weight |
|-----------|-------|--------|
| Midterm | 1 | 30% |
| Term project | 1 | 30% |
| Final | 1 | 40% |

## Weekly plan

| # | Topic | Note |
|---|-------|------|
| 1 | What is entrepreneurship? | [weeks/01](weeks/01-what-is-entrepreneurship.md) |
| 2 | Classification, advantages and disadvantages | [weeks/02](weeks/02-classification.md) |
| 3 | Opportunities, creativity, innovation | [weeks/03](weeks/03-opportunity-and-creativity.md) |
| 4 | Entrepreneurship in Türkiye and the world | [weeks/04](weeks/04-examples.md) |
| 5 | Economic, legal, technical, financial studies | [weeks/05](weeks/05-feasibility-studies.md) |
| 6 | Defining the venture, choosing a location | [weeks/06](weeks/06-founding-and-location.md) |
| 7 | Market research | [weeks/07](weeks/07-market-research.md) |
| 8 | The marketing plan | [weeks/08](weeks/08-marketing-plan.md) |
| 9 | The production plan | [weeks/09](weeks/09-production-plan.md) |
| 10 | The management and HR plan | [weeks/10](weeks/10-management-and-hr-plan.md) |
| 11 | The financial plan | [weeks/11](weeks/11-financial-plan.md) |
| 12 | The business model | [weeks/12](weeks/12-business-model.md) |
| 13 | Famous entrepreneurs I | [weeks/13](weeks/13-famous-entrepreneurs-i.md) |
| 14 | Famous entrepreneurs II | [weeks/14](weeks/14-famous-entrepreneurs-ii.md) |

## How to study with this repository

**1. Pick your project idea in week 3 and keep it.** Weeks 5 through 12 each ask
for one more section of a plan for the *same* venture. If you carry one idea
through, the project (30%) is finished by week 12 as a by-product of attending.

**2. Open the week you are on** in [`weeks/`](weeks/). This course is definitional —
if you can define every bolded term in a week, you know that week.

**3. Use the CSE 321 statistics for week 7.** Market research is sampling; you have
already done confidence intervals.

**4. The exams come from KOSGEB.** The midterm is KOSGEB's *Geleneksel Girişimcilik* training,
the final its *İleri Girişimcilik* training. [`kosgeb/`](kosgeb/README.md) has the KOSGEB handbook
(PDF) and a study note for each of its 16 chapters, with video summaries and the book's own
self-test answers. [`exams/undated-kosgeb-sinav3/`](exams/undated-kosgeb-sinav3/) holds material a
previous student collected for an exam on it. [`exams/2026-2027-quiz-havuzu/`](exams/2026-2027-quiz-havuzu/)
has the Moodle quiz questions with answers, sorted by course video and KOSGEB chapter; solve them as a
quiz on the [lab page](https://akdenizos.org/lab/cse-483/quiz-havuzu.html).
Practice questions that have not appeared in a quiz are kept apart in
[`exams/2026-2027-ek-sorular/`](exams/2026-2027-ek-sorular/). Read the chapter notes, each with a link to
its own questions, on the [lab's KOSGEB page](https://akdenizos.org/lab/cse-483/kosgeb.html).

**5. Write under your own `## Notes — <Name> (<term>)` heading** at the bottom of each week note.

**6. Read the course videos.** [`resources/videos/`](resources/videos/index.html) has one
illustrated page for each of the 15 *Entrepreneurship for Engineers* (TTE01x) videos, in English
and in [Turkish](resources/videos/tr/index.html). Read them on the
[lab page](https://akdenizos.org/lab/cse-483/video-notlari.html), which loads them from this repository.

## Layout

```
README.md        This page
course-info.md   Glossary (Turkish ↔ English)
weeks/NN-*.md    One file per week: the shared plan on top, everyone's notes below
lab/             What the lab shows for this course: menu, interactive lessons, search index
exams/           Quiz question pool (2026-2027), KOSGEB set (undated) and how to add a paper
resources/       Syllabus PDF
resources/videos/  Illustrated notes on the 15 course videos, one HTML page each; Turkish in tr/
kosgeb/          KOSGEB handbook (PDF) and chapter notes in Turkish: geleneksel/ (midterm), ileri/ (final)
```

## Source of truth

This repository holds the questions, KOSGEB notes, video notes and interactive lessons. The
[lab](https://akdenizos.org/lab/cse-483/) reads them from the `main` branch and keeps no copy, so
write and correct them here. [`lab/`](lab/README.md) has the lessons and the lab's menu;
`python3 exams/olustur.py` refreshes the menu and the search index from the questions, chapters and
video pages.

## Taking notes

Open the week, scroll to the bottom, write under your own heading:

```markdown
## Notes — <Name> (<term>)
### Lecture
### Worked out by hand
### Questions
### Exam-worthy
```

Add your heading below the existing ones and never edit someone else's section —
different sections merge in git without conflicts.

Your section is **yours**. The shared plan at the top of the week is not — if the
course changed, fix it there so the next person gets the corrected version.

## Who changes what

| What | Who edits it | When |
|------|-------------|------|
| Top of `weeks/NN-*.md` (goals, key concepts, practice) | **anyone** | Only when the course itself changes — a new topic, a better reading, a correction. |
| `## Notes — <you>` in a week file | **only you** | Every week. |
| `course-info.md`, `exams/README.md` | **anyone** | When you learn something durable: a new exam pattern, a better source. |
| `kosgeb/` | **anyone** | When KOSGEB changes its training or handbook, or a newly unlocked video needs a summary. |
| `assignments/<term>-<you>/` | **only you** | Your assignments, projects (the term project), submissions. |
| `resources/<term>/` | **anyone in that term** | Slides, syllabus and lab sheets the instructor issued that term. |
| `exams/` | **anyone** | When you get hold of a new paper — blank or answered. Put the writer's surname in the filename (`2026-2027-final-answered-altungoz.pdf`). |

Two students in different years never touch the same file except to improve the
shared plan — which is the point.

## Terms

| Term | Instructor | Schedule | Midterm | Final | Notes |
|------|-----------|----------|---------|-------|-------|
| Fall 2026-2027 | TBD — fill in during week 1 | Fridays 10:30–12:20, D205 | KOSGEB *Geleneksel Girişimcilik*: questions from its videos and handbook chapters 1–8 ([kosgeb/](kosgeb/README.md)) | KOSGEB *İleri Girişimcilik* (handbook chapters 9–16) | Efe — in every week file |
| undated | — | — | — | — | KOSGEB exam material collected by a previous student ([exams/undated-kosgeb-sinav3/](exams/undated-kosgeb-sinav3/)) |

## Contributing

Add a row to the Terms table naming the instructor and dates. Put your notes in
your own section of each week file and your project in `assignments/<term>-<you>/`.
Keep the shared plan at the top of each week file and `course-info.md` general.
Material from a term whose author is not known goes in `assignments/<term>-unattributed/`.
Use a lowercase, hyphenated name in paths — `efe-kurucay`, not `Efe Kuruçay`.
