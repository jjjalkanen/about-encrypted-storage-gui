import os
import subprocess
import sys
import time

import pytest
from selenium import webdriver
from selenium.webdriver.firefox.options import Options


@pytest.fixture(scope="session")
def http_server():
    """Start a local HTTP server for the duration of the test session."""
    proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", "8765"],
        cwd=str(__import__("pathlib").Path(__file__).resolve().parent.parent),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    # Give the server a moment to start
    time.sleep(1)
    yield proc
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture
def driver(http_server):
    """Create a headless Firefox WebDriver, navigate to the app, and speed up encryption."""
    opts = Options()
    opts.add_argument("--headless")
    firefox_bin = os.environ.get("FIREFOX_BINARY")
    if firefox_bin:
        opts.binary_location = firefox_bin
    drv = webdriver.Firefox(options=opts)
    drv.get("http://localhost:8765/index.html")

    # Speed up encryption for tests
    drv.execute_script(
        "window.__APP_CONFIG__.encryptionDuration = 500;"
        "window.__APP_CONFIG__.progressInterval = 25;"
    )

    yield drv
    drv.quit()
