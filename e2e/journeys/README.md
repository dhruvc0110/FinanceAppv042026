# Journeys

One script per top job in REVIEW_BRIEF.md. Each opens the app on the demo database, walks the happy path, takes screenshots into `e2e/out/`, and prints PASS or FAIL with the reasons (missing elements, page errors, crashes).

Run all: `node e2e/run.cjs` (after `cd e2e && npm install` once). Run one: `node e2e/journeys/03-ask.cjs`.

Journeys 02 and 08 use a phone-sized screen. The reviewer extends these only through proposals Dhruv approves in IMPROVEMENTS.md.
