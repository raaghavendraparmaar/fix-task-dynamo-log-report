import json
import re
from collections import Counter
from pathlib import Path

LOG_PATH = Path("/app/access.log")
REPORT_PATH = Path("/app/out.json")

LOG_LINE_RE = re.compile(r'^(\S+) \S+ \S+ \[[^\]]+\] "(\S+) (\S+) \S+" (\d+) (\S+)')

REQUIRED_KEYS = {"total_requests", "unique_ips", "top_path"}


def _parse_log():
    ips = []
    paths = []
    for line in LOG_PATH.read_text().splitlines():
        if not line.strip():
            continue
        m = LOG_LINE_RE.match(line)
        assert m, f"log line did not match expected format: {line}"
        ip, method, path, status, size = m.groups()
        ips.append(ip)
        paths.append(path)
    return ips, paths


def test_report_exists():
    """The agent produced a report file."""
    assert REPORT_PATH.exists(), "no out.json found"


def test_report_nonempty():
    """The report file is not empty."""
    assert REPORT_PATH.stat().st_size > 0, "out.json is empty"


def test_output_is_valid_json():
    """instruction.md step 2: 'Produce a JSON report...'"""
    json.loads(REPORT_PATH.read_text())


def test_required_keys_present():
    """instruction.md step 2: '...containing exactly these fields:
    total_requests, unique_ips, top_path.'"""
    report = json.loads(REPORT_PATH.read_text())
    missing = REQUIRED_KEYS - report.keys()
    assert not missing, f"missing required fields: {missing}"


def test_total_requests_correct():
    """instruction.md step 2: 'total_requests: the total number of
    requests in the log.'"""
    report = json.loads(REPORT_PATH.read_text())
    _, paths = _parse_log()
    expected = len(paths)
    assert report["total_requests"] == expected, (
        f"expected total_requests={expected}, got {report['total_requests']}"
    )


def test_unique_ips_correct():
    """instruction.md step 2: 'unique_ips: the number of distinct
    client IP addresses in the log.'"""
    report = json.loads(REPORT_PATH.read_text())
    ips, _ = _parse_log()
    expected = len(set(ips))
    assert report["unique_ips"] == expected, (
        f"expected unique_ips={expected}, got {report['unique_ips']}"
    )


def test_top_path_correct():
    """instruction.md step 2: 'top_path: the single path requested
    most often in the log.'"""
    report = json.loads(REPORT_PATH.read_text())
    _, paths = _parse_log()
    expected = Counter(paths).most_common(1)[0][0]
    assert report["top_path"] == expected, (
        f"expected top_path={expected}, got {report['top_path']}"
    )