#!/usr/bin/env python3
"""Measure download throughput with ten sequential HTTP requests."""

import argparse
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


REQUEST_COUNT = 10
CHUNK_SIZE = 64 * 1024


def measure(url: str, timeout: float) -> tuple[list[float], int, float]:
    """Return individual request times, downloaded bytes and total elapsed time."""
    durations: list[float] = []
    total_bytes = 0
    run_started = time.perf_counter()

    for attempt in range(1, REQUEST_COUNT + 1):
        started = time.perf_counter()
        request = Request(url, headers={"User-Agent": "etolegko-speedtest/1.0"})
        # urlopen follows redirects; the response context stays open until fully read.
        with urlopen(request, timeout=timeout) as response:
            size = 0
            while chunk := response.read(CHUNK_SIZE):
                size += len(chunk)
        elapsed = time.perf_counter() - started
        durations.append(elapsed)
        total_bytes += size
        print(f"Request {attempt:2}/{REQUEST_COUNT}: {elapsed:.3f} s, {size} bytes")

    total_elapsed = time.perf_counter() - run_started
    return durations, total_bytes, total_elapsed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="HTTP(S) URL of a file to download")
    parser.add_argument("--timeout", type=float, default=30.0, help="timeout per network operation in seconds (default: 30)")
    args = parser.parse_args()

    parsed = urlsplit(args.url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        parser.error("url must be a valid HTTP or HTTPS URL")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")

    try:
        durations, total_bytes, total_elapsed = measure(args.url, args.timeout)
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        print(f"Download failed; no result reported: {exc}", file=sys.stderr)
        return 1

    average = sum(durations) / REQUEST_COUNT
    speed = total_bytes / total_elapsed / (1024 * 1024)
    print(f"\nAverage request time: {average:.3f} s")
    print(f"Total downloaded: {total_bytes} bytes ({total_bytes / (1024 * 1024):.2f} MiB)")
    print(f"Total elapsed: {total_elapsed:.3f} s")
    print(f"Download speed: {speed:.2f} MiB/s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
