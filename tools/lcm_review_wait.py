"""Module: tools/lcm_review_wait.py
Purpose: Wait for the next request of the review display and hand it to the AI host that started the wait.
Path: LCM_Inventory/tools/lcm_review_wait.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 12:00:00

Implementation Choices (review display prototype): requests are JSON files in data/review_requests, taken oldest
first; a taken file is renamed to *.taken, so it is handed over once. While waiting, listening.json holds the time of
the last look, so that the display can say whether an AI listens. The AI host runs this as a background command; its
end resumes the host. Standard library only.

Usage: python -I lcm_review_wait.py [--timeout <seconds>] [--interval <seconds>] [--root <git root>]
Exit codes: 0 = a request is printed, 3 = the timeout passed without one.
"""

import argparse
import datetime
import json
import os
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')


def folder_of(root):
    return Path(root) / 'LCM_Inventory' / 'data' / 'review_requests'


def take(folder):
    """The oldest open request, renamed to *.taken; None when there is none."""
    for path in sorted(folder.glob('*.json')):
        if path.name == 'listening.json':
            continue
        try:
            request = json.loads(path.read_text(encoding='utf-8-sig'))
            os.replace(path, path.with_suffix('.taken'))
        except (OSError, ValueError):
            continue  # still being written
        return request
    return None


def wait(root, timeout, interval):
    folder = folder_of(root)
    folder.mkdir(parents=True, exist_ok=True)
    end = time.monotonic() + timeout if timeout else None
    beat = folder / 'listening.json'
    try:
        while True:
            request = take(folder)
            if request is not None:
                return request
            if end and time.monotonic() >= end:
                return None
            beat.write_text(json.dumps({'seen': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                        'interval': interval}), encoding='utf-8')
            time.sleep(interval)
    finally:
        beat.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Wait for the next request of the review display.')
    parser.add_argument('--timeout', type=float, default=0, help='seconds; 0 waits without limit')
    parser.add_argument('--interval', type=float, default=2)
    parser.add_argument('--root', default=str(Path(__file__).resolve().parents[2]))
    args = parser.parse_args(argv)
    request = wait(args.root, args.timeout, args.interval)
    if request is None:
        print('no request')
        return 3
    print(json.dumps(request))
    return 0


if __name__ == '__main__':
    sys.exit(main())
