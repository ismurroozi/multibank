# Frontend automation

This repository uses Python, pytest, and Playwright to run browser-based
frontend checks with Chromium.

## Setup

Create and activate a virtual environment, then install the Python dependencies
and Playwright's Chromium browser:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
```

On Linux CI, install the browser's system dependencies with
`python -m playwright install --with-deps chromium`.

## Run the checks

Start the frontend, then run:

```sh
python -m pytest
```

The homepage smoke test in `tests/test_homepage.py` navigates to `/` and checks
that the server returns a successful HTTP response. The default base URL is
`http://127.0.0.1:3000`; override it for another frontend URL with:

```sh
python -m pytest --base-url http://127.0.0.1:8080
```
