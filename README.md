# Storage Encryption UI

A browser-based UI for simulating storage device encryption with progress tracking.

## Live Demo

Enable GitHub Pages on your repo (Settings > Pages > Source: main branch, root) and visit:

`https://<user>.github.io/<repo>/`

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start the dev server:

```bash
python3 serve.py
```

Then open http://localhost:8765/index.html

## Running Tests

```bash
pytest tests/ -v
```

Firefox and [geckodriver](https://github.com/mozilla/geckodriver/releases) must be on your PATH.

To use a custom Firefox binary:

```bash
FIREFOX_BINARY=/path/to/firefox pytest tests/ -v
```
