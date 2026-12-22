"""Check that a deployed app is healthy. Exits 1 if it is not.

Usage: python3 scripts/smoke_check.py http://HOST
"""
import sys
import time
import urllib.error
import urllib.request

ATTEMPTS = 10
DELAY_SECONDS = 3
TIMEOUT_SECONDS = 5


def check(url):
    """Return (healthy, description) for one request."""
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            return response.status == 200, f"HTTP {response.status}"
    except urllib.error.HTTPError as error:
        return False, f"HTTP {error.code}"
    except OSError as error:
        return False, f"no response ({error})"


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/smoke_check.py http://HOST")
        return 2

    url = sys.argv[1].rstrip("/") + "/health"
    for attempt in range(1, ATTEMPTS + 1):
        healthy, result = check(url)
        print(f"Attempt {attempt}/{ATTEMPTS}: {result}", flush=True)
        if healthy:
            print("Smoke test passed")
            return 0
        if attempt < ATTEMPTS:
            time.sleep(DELAY_SECONDS)

    print("Smoke test FAILED: /health never returned 200")
    return 1


if __name__ == "__main__":
    sys.exit(main())
