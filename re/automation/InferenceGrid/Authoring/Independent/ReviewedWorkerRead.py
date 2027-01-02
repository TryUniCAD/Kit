# SPDX-License-Identifier: MIT
import os
from pathlib import Path
import re


def configure_reviewed_read(reader, ranking):
    if 'reviewed_roster_sha256' not in ranking:
        return None
    pin = ranking['reviewed_roster_sha256']
    if not isinstance(pin, str) or re.fullmatch(r'[0-9a-f]{64}', pin) is None:
        raise ValueError('invalid reviewed roster SHA-256 in ranking')
    directory = Path(os.environ.get('GAP_REVIEWED_RULES', ''))
    if not directory.is_absolute():
        raise ValueError('GAP_REVIEWED_RULES must name an absolute knowledge store path')
    reader['reviewed_rules'] = str(directory)
    return pin


def check_reviewed_read(report, expected):
    if expected is not None:
        roster = report.get('reviewed_roster')
        if not isinstance(roster, dict) or roster.get('sha256') != expected:
            raise ValueError('working read reviewed roster differs from ranking')
