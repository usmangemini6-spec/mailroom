# Mailroom

Mailroom is a command-line tool for one newsletter: Kettlebird Tea's Steep Club. It reads the subscribers, checks an issue, and sends it to a practice mail server.

## Rules

- Use uv for everything (`uv run`, `uv add`, `uv sync`). Never call pip or python directly.
- Never use a real person's email address. Use @example.com, and @resend.dev for practice sends.
- Commit and push after every step.
- Run `uv run mailroom` and `uv run pytest` and check both work before each commit, so every commit is a known-good point.
- The checks are now tests. They live in `tests/`, one test per behavior, each named for the behavior it checks.
- Test first, code second. Before writing any new code, write the user's prediction in `notes/predictions.md`, then write it as a test in `tests/`, run `uv run pytest` and show it fail, then write the code until the test passes.
- I decide the test cases and their answers. Never change an expected answer to make a test pass.
- One module per job. Only the commands module prints.
- Pass Subscriber and Issue objects around, never raw rows or raw text. Only `load_subscribers` and `parse_issue` turn raw rows and text into objects.
- Data from outside goes through the model before any code uses it.
- Report every problem with its row. No traceback for a user's mistake.
- Every function has type hints, and `uv run pyright` must be clean. When pyright finds a problem, fix the call, not the hint.
- Never read today's date inside the logic. Pass the run date in. Only the command line may read today's date.
- The key and the server address come from the environment (`RESEND_API_KEY`, `RESEND_API_URL`). Sending works only against localhost.
- Handle each status on purpose. Never retry a 4xx.
- Send with a limit on how many at once.
- Send with httpx. Do not use the resend package.
- When something breaks, show me the full error before changing anything.

## How I learn

- I am new to Python. I have completed up to 14.9 of https://agentfactory.panaversity.org/building-ai-workers/programming-fundamentals/ and I update this number as I learn.
- Write only with what I have learned. If something new would really help, stop and tell me its name in one line. I decide.
- When the code uses something new, show me that piece first and ask me to predict what it does. Stay quiet while I guess. Then run it, and explain a line only when I ask.
