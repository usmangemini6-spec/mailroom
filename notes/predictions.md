# Predictions

## Reading the subscribers file (data/subscribers.csv)

My prediction, written before any code:

- Total subscribers = 24
- daily dinner = 8
- tea curious = 8
- gift buyers = 8

## The newsletter run date and "the last 30 days"

The newsletter goes out on the first Monday of every month, starting from December 2026.

My prediction, written before any code:

- Run date 20 November 2026. Does "the last 30 days" include someone who joined on 21 October 2026? **No.**
- Why: a month has at most 31 days, and 21 October 2026 would be the 32nd day.
- In February the count will be at most 28 or 29 days, depending on the leap year.

### Revised, before any code

- "The last 30 days" includes the day exactly 30 days back. So with run date 20 November 2026, someone who joined on 21 October 2026 **is included** in this newsletter cycle.
- The newsletter for that cycle goes out on **5 December 2026**.

### Corrected after running the check

- 5 December 2026 is a Saturday. The first Monday of December 2026 is **7 December 2026**, so that is the send date.
- 21 October being included was confirmed.

## Subscribers in the last 30 days, and the next send

My prediction, written before any code:

- With the run date 2026-11-20, **7** subscribers joined in the last 30 days. Someone who joined on 2026-10-21 counts.
- The next send is the first Monday of the next month:
  - run date 2026-11-20 gives **2026-12-07**
  - run date 2026-12-07 gives **2027-01-04**
- Commands to add: `subscribers --since-days 30` and `next-send`, both with an optional `--run-date`. Only the command line may read today's date.

## Checking the subject line

My prediction, written before any code. `check_subject(issue_text)` returns a list of problems, and the list is empty when the subject is fine. The subject is the `Subject: ...` line, 50 characters or fewer.

- "The Steep Club opens Monday": no problems
- "Your Steep Club box ships on Monday with new teas." (50 characters): no problems
- "Your Steep Club box ships on Monday with fresh teas" (51 characters): one problem, too long
- an empty subject: one problem, empty
- a subject of only spaces: one problem, empty
- no Subject line at all: one problem, missing

## Checking the other email rules

My prediction, written before any code. `check_issue(issue_text)` returns a list of problems for all five rules in `docs/email-rules.md`, and the list is empty when the issue is fine.

- `issues/issue-01.md`: no problems
- a preview of 91 characters: one problem
- no `{{first_name}}` in the body: one problem
- two links: one problem. A link starting `http://` still counts as a link
- no footer, and no greeting: two problems

Then a command: `uv run mailroom check <issue file>` prints every problem on its own line and exits 1, or prints OK and exits 0.

## The check command with no file

My prediction, written before any code. `uv run mailroom check` with no issue file is one problem, "No issue file given", so the command prints it and exits 1 like any other problem. It must not crash.

## The footer at the end, and the sign-off

My prediction, written before any code. Rule 5 says the issue ends with a sign-off, then the two-line footer. Gaps 1 and 2 only. The greeting position is left out, and subject-then-preview order is on hold.

Footer at the end:
- the footer lines at the very top, everything else after them: one problem
- the footer lines at the end, as in issue 01: no problems
- the two footer lines separated by other text: one problem

Sign-off before the footer:
- a sign-off is a non-empty line right before the footer, after a blank line, and it is not the link line
- the footer straight after the link line, with no sign-off: one problem
- issue 01: no problems

## How the subject length is counted

My prediction, written before any code. The subject limit of 50 counts characters (Python code points, what `len` gives), not bytes. An emoji with a skin tone is two characters.

- `👍🏽 Thanks for joining` (21 characters, 27 bytes): no problems
- a subject of 51 characters that includes `👍🏽`: one problem, too long

## Crash, or a wrong answer?

My prediction, written before any code. Which is worse: a crash, or a wrong answer?

- A crash is the better answer. A wrong answer is worse than a crash.

## A run date passed as the wrong kind of thing

The problem: a teammate passes the run date as the text "2026-11-20" instead of a date. Python does not complain until that line runs, if it complains at all.

My prediction: **a crash is the better answer.**

Found when checked (no code changed):
- A date compared with the text "2026-11-20" with `==` gives `False`, no error. It is silently wrong.
- A date minus the text "2026-11-20" crashes with `TypeError`.
- `uv run mailroom subscribers --run-date 20-11-2026` crashes with `ValueError: Invalid isoformat string: '20-11-2026'` and exits 1.

## Wrong run dates crash

My prediction, written before any code. The run date is passed in as text like "2026-11-20", and that stays. A run date of the wrong kind must crash, not quietly give an answer.

- `in_last_30_days("2026-10-21", date(2026, 11, 20))`, a real date instead of text: crashes with `TypeError`
- `in_last_30_days("2026-10-21", "20-11-2026")`, text in the wrong shape: crashes with `ValueError`
- Not decided: making the text "2026-11-20" itself crash. That would change the function and the existing tests.

## Showing a subscriber's name instead of {{first_name}}

My prediction, written before any code: `print(subscriber)` will show the subscriber's name, instead of `{{first_name}}`.

## Subscriber and Issue as objects

My prediction, written before any code. Rows and issue text should not be passed around raw. `Subscriber` is a dataclass. `Issue` is a class with its subject, preview, body, links, and `personalize(first_name)`.

- `issues/issue-01.md` has one link, `https://kettlebird.example/steep-club`
- `personalize("Ayesha")` puts `Ayesha` where `{{first_name}}` was, and leaves `{{unsubscribe_url}}` as it is
- the first row of `data/subscribers.csv` loads as a `Subscriber` whose `first_name` is `Ayesha`

My guess for what `print(subscriber)` shows once `Subscriber` is a dataclass: **all six fields**, like `Subscriber(first_name='Ayesha', last_name='Khan', ...)`. This replaces my earlier guess that it shows only the name.

Decisions for the objects:
- `issue.links` lists markdown links only, like `[text](https://...)`. Bare URLs do not count.
- `personalize` replaces `{{first_name}}` everywhere it appears: subject, preview and body.
- No `Subject:` line is "missing" and `Subject:` with nothing after it is "empty". `issue.subject` is `None` when the line is absent.

## full_name on Subscriber

My prediction, written before any code. `subscriber.full_name` is read like a field, with no brackets. It is the last name, a comma and a space, then the first name.

- the first row of `data/subscribers.csv` (Ayesha Khan): `Khan, Ayesha`
- a subscriber with an empty last name and first name Ayesha: `Ayesha`, with no comma and no trailing space

Added after the first two cases: a subscriber whose last name is only spaces, with first name Ayesha, gives `Ayesha`. A spaces-only last name counts as empty.

Added: missing first names.
- last name Khan and an empty first name: `Khan`, with no comma and no leading space
- last name Khan and a first name of only spaces: `Khan`. A spaces-only first name counts as empty.
- both names empty: empty text, with no comma

## Importing the new signups

My prediction, written before any code: importing `data/new-signups.csv` will add **7 rows** to the subscribers. `data/subscribers.csv` goes from 24 rows to 31.

More on the import. `data/new-signups.csv` has 8 rows below the header, numbered 1 to 8:
1 Maria Lopez, 2 Omar Farooq, 3 Lena Weber, 4 Kofi Mensah, 5 Hana Sato, 6 Sara Ali, 7 Tom Lee, 8 Ines Costa.

My prediction: the import takes rows 1, 2 and 4 to 8, which is **7 rows**, and **skips row 3** (Lena Weber, whose consent is empty). `data/subscribers.csv` goes from 24 rows to 31.

## Checking the new signups with a model

My prediction, written before any code. `Subscriber` becomes a Pydantic model: an email address, one of our three groups (`tea-curious`, `gift-buyers`, `daily-drinkers`), a real date, and consent that is not empty. `mailroom import <file>` prints each row as accepted or rejected, with the reason. Data from outside goes through the model before any code uses it.

For `data/new-signups.csv`:
- accepted: Maria, Sara, Tom, Ines
- rejected: Omar (empty email), Lena (empty consent), Kofi (group "Gift Buyers" is not one of the three), Hana (date 21/10/2026 is not a real date)

This replaces my earlier prediction that the import takes 7 rows and skips only row 3. It is now 4 accepted and 4 rejected.

## "Gift Buyers" becomes gift-buyers

My decision, written before any code, replacing my earlier prediction that Kofi is rejected. The model accepts "Gift Buyers" by turning it into `gift-buyers` first: capitals become small letters, outer spaces are removed, and inner spaces become hyphens. After that the group must still be exactly one of the three, so "Gift Shoppers" is still rejected.

For `data/new-signups.csv`:
- accepted: Maria, Kofi (stored as `gift-buyers`), Sara, Tom, Ines
- rejected: Omar (empty email), Lena (empty consent), Hana (date 21/10/2026)

## Two rules of our own: example.com, and not after the run date

My prediction, written before any code. Two accepted rows are still wrong for us.
- Sara is not at @example.com. The model checks this, because it is about the row alone: an email must end in `@example.com`.
- Tom joined after the run date. The model cannot check this, because it needs the run date and the model only sees one row. A separate check takes the date and the run date. The run date is passed in. A date on the run date itself is fine, because it is not after.

For `data/new-signups.csv`, with the run date 2026-11-20:
- accepted: Maria, Kofi (stored as `gift-buyers`), Ines
- rejected: Omar (empty email), Lena (empty consent), Hana (date 21/10/2026), Sara (email is not @example.com), Tom (joined 2027-01-15, after the run date)

## Bad data is a report, not a crash

My prediction, written before any code. Reading subscribers returns the good ones and every problem, each problem with its row and field. Commands print all the problems and exit with 1. A user's mistake never shows a traceback.

Two things stop everything with one plain sentence and exit with 2: no file, and wrong columns. "Wrong columns" means the header line is wrong. One row with the wrong number of values is only a problem in the report.

For `data/new-signups.csv`, with the run date 2026-11-20 (this replaces my count of 2 good and 6 problems, which only fits if Kofi is rejected):
- **3 good subscribers**: Maria, Kofi, Ines
- **5 problems**: row 2 email (Omar), row 3 consent (Lena), row 5 joined_on (Hana), row 6 email (Sara), row 7 joined_on (Tom)

## mailroom send --dry-run

My prediction, written before any code. `mailroom send <issue> --dry-run --run-date 2026-12-07` checks the issue first, then writes `outbox/plan.json`: one entry per subscriber with `to`, `subject` and `text`. The text has every placeholder filled: their first name, the company address `12 Leaf Lane, Portland, OR 97201`, and the unsubscribe link `https://kettlebird.example/unsubscribe`. The plan also has the run date. `outbox/` is kept out of git.

- 24 entries
- the first entry is to `ayesha.khan@example.com`, and its text has "Hi Ayesha"
- an issue that fails the check writes no plan

Decided while writing the tests, for me to check:
- the file is `{"run_date": ..., "entries": [...]}`, so the run date is written once at the top
- `text` is the body of the issue, with the blank lines around it removed
- no `{{` is left in any entry

## mailroom send --from-plan

My prediction, written before any code. `mailroom send --from-plan outbox/plan.json` reads the plan back through a model and checks it again. It does not build a plan and it does not send anything yet. It needs no --dry-run.

The only rule is the subject: a subject of more than 50 characters fails, and exactly 50 passes. This is the same limit as `check_subject`, so the plan is not looser than the issue check. Nothing else is checked for now: not `to`, not `text`, not `run_date`, not an empty list of entries.

- a plan written by `mailroom send <issue> --dry-run` passes the check
- a subject of 51 characters fails, and the problem says which entry: `Entry 2: subject: ...`
- a subject of exactly 50 characters passes
- every bad entry is reported, not only the first
- problems print, then exit with 1. A passing plan prints OK.

Not decided yet, for me to answer: what a missing plan file or a plan that is not JSON should say. 

## What the server sends back

My prediction, written before any code. When we send a good email to the practice server, the server sends back a status code of 200, and the body of the reply will be all the emails we prepared and checked in `outbox/plan.json`.

## mailroom send-one

My prediction, written before any code. `mailroom send-one <issue> --to delivered@resend.dev` sends one email to the practice server with httpx: `POST /emails` with `from` onboarding@resend.dev, `to`, `subject` and `text`, and the key as a Bearer header. It prints the status code and the id, then GETs the email back and prints its status.

The server's address and the key come from the environment: `RESEND_API_URL` and `RESEND_API_KEY`, with the defaults `http://localhost:4000` and `re_practice`. Sending works only against localhost.

Two guards, both before any request is made:
- refuse to send unless the address is localhost
- refuse any recipient not at @example.com or @resend.dev

Tests must not need the server. They use a fake one.

Decided while answering questions:
- "its status" is the `last_event` field of the GET reply (for example `delivered`)
- the text is the issue with the first subscriber's first name (Ayesha), but it goes to the `--to` address
- a refused guard prints one sentence and exits 2; an issue that fails the check prints its problems and exits 1; a server that can't be reached exits 2

Cases I chose for the tests, for me to check:
- the address `http://localhost:4000` and `http://127.0.0.1:4000` pass; `https://api.resend.com` and `http://localhost.evil.com:4000` are refused
- recipients at @example.com and @resend.dev pass; `x@gmail.com` and `x@example.com.evil.com` are refused
- a refused send never reaches the server
- the POST goes to `/emails` with the Bearer header and the four fields
- the reply's status code and id come back; a reply without an id gives no id
- the GET goes to `/emails/<id>` and returns `last_event`
- a server that can't be reached is an InputError

And the earlier prediction stands: for a good email the server sends back 200, and the body will be the emails we prepared in plan.json.

## When the server says the email was created

My prediction, written before any code. `mailroom send-one` also prints when the server says the email was created. It is the `created_at` field of the GET reply, printed as the server sends it, on its own line after the email status: `Created at: 2026-12-05T11:43:47.476Z`. It is the server's time, not ours, and our code does not read today's date.

## Each server answer on purpose

My prediction, written before any code. Each answer from the server gets its own plain message, and none is retried.
- **422**: shows the server's own message, for example `The server refused the email: Missing required field: subject`. One request only. A 4xx is never retried, because sending the same thing again gets the same answer.
- **404**: says the id is unknown: `The server does not know the email id <id>`.
- **No connection**: says the practice server is not running, and how to start it: `The practice server is not running at http://localhost:4000. Start it with: npx emulate@0.12.3 start --service resend`.

Assumed while writing the tests, for me to check: all three exit with 2; any other status keeps one plain sentence (`The server answered <code>: <message>`) and is not tested.

## A 401 from the service

My prediction, written before any code. A 401 means the key was refused. Mailroom says one sentence, `The server refused the key. Check RESEND_API_KEY.`, and exits with 2. It is never retried, because the same key gets the same answer. The message never prints the key itself.

The test uses a fake server at localhost that answers 401. The real service is never reached, because sending works only against localhost.

## mailroom send, one by one and at once

My prediction, written before any code. `mailroom send <issue> --run-date 2026-12-07 --latency 0.3` builds the plan, checks it again, then sends the whole plan one by one. It waits the latency before each request and prints the time it took, as one line at the end: `Sent 24 emails in 7.4 seconds`. With 24 emails and 0.3 seconds each, about 7.2 seconds of waiting, so a bit over 7.2.

`--at-once 5` is the same send with asyncio, at most 5 at a time. The results come back in the plan's order. With 24 emails, 5 at a time and 0.3 seconds each, the waiting is 5 rounds (24 divided by 5, rounded up): about 1.5 seconds, so a bit over 1.5.

Tests first: the order is kept, and never more than 5 run at once.

Decided while answering questions, for me to check:
- the plan is built, read back through the model, then sent: a bad issue or a bad plan sends nothing and exits 1
- one email that fails does not stop the rest. Every entry is tried once and never retried. Every failure is listed with its entry number, and the exit is 1
- a server address that is not localhost refuses the whole send before any request, with exit 2
- `--at-once` below 1 is refused with one sentence and exit 2, because a limit of 0 would wait forever

Cases I chose for the tests, for me to check:
- one by one: the order is kept; each request waits the latency (3 emails at 0.1 take at least 0.25 seconds); a failed email does not stop the rest
- at once: the order is kept even when the first email finishes last; with a limit of 5 never more than 5 run at once; and several do run at once (a send that never overlaps would pass the first test)

## The same send with the official resend package

My prediction, written before any code. The same send, written with the official `resend` package and pointed at the practice server with `RESEND_API_URL`, gives the same answers as our httpx version:
- a good email gets an id
- a missing subject is refused with the server's own message, and not retried
- no connection says the practice server is not running
- the guards still stand: not localhost and not @example.com / @resend.dev are refused before any request

Not decided yet: whether the package shows the status code, and which parts the package does for us (the request, the exceptions, the timeout, the retries). I will read its source to find out.

## Retries, and a log line for each

My prediction, written before any code. Mailroom retries a send only when the failure may be temporary: a 5xx from the server, or no connection. A 4xx is never retried (a 422, 404, 401 or 429 gets the same answer again). There are 3 tries in all: the first, then a retry after waiting 1 second, then a last retry after waiting 2 seconds. Then it gives up and reports the failure with its entry number, and the send carries on with the next email.

Every retry is logged with its try number and its wait, one line per retry, printed by the commands module after the send, in the plan's order:
`Try 2 of 3 for person1@example.com after waiting 1.0 seconds (503)`
`Try 3 of 3 for person1@example.com after waiting 2.0 seconds (no connection)`

Because a lost reply could make a retry send the same email twice, every email carries an `Idempotency-Key` header, the same on every try of that email: `mailroom-<run date>-<address>`, for example `mailroom-2026-12-07-ayesha.khan@example.com`.

Decided while writing the tests, for me to check:
- the wording of the log line, above, with "Try 2 of 3" (the second try is the first retry), not "Retry"
- a retry keeps its place at the gate, so `--at-once 5` still means never more than 5 at once
- a 429 is a 4xx, so it is not retried, even though it means "wait and try again". I decide if that changes.

Cases I chose for the tests, for me to check:
- a 503 then a 200: the email is sent, with 1 retry line
- three 503s: it gives up after exactly 3 requests, with 2 retry lines, and an error that says it gave up after 3 tries
- a 422, and a 429: exactly 1 request and no retry line
- no connection, then a connection: the email is sent, with the line `(no connection)`
- the waits show in the log line (0.01 and 0.02 seconds in the tests, so they stay fast)
- every try of one email carries the same `Idempotency-Key`, `mailroom-2026-12-07-person0@example.com`
- at once: one email that needs a retry still comes back in the plan's place, and the others are untouched
