"""Kurzer Test nach dem Deploy: antwortet der Dienst richtig und schnell genug?"""

import time
import urllib.error
import urllib.request


def request(url: str, expect: int, max_ms: int, timeout: float = 10) -> tuple[bool, str]:
    if not url.startswith(("http://", "https://")):
        raise ValueError("target muss mit http:// oder https:// beginnen")
    started = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except OSError as error:
        return False, f"nicht erreichbar: {getattr(error, 'reason', error)}"
    elapsed = round((time.monotonic() - started) * 1000)
    if status != expect:
        return False, f"HTTP {status}, erwartet {expect}"
    return elapsed <= max_ms, f"HTTP {status} in {elapsed} ms (Grenze {max_ms} ms)"
