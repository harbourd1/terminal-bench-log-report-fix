import json
import re
from collections import Counter
from pathlib import Path


REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")
LOG_PATTERN = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[[^]]+\]\s+"(?P<method>\S+)\s+(?P<path>\S+)\s+HTTP/[^\"]+"'
)


def expected_report() -> dict[str, int | str]:
    paths: Counter[str] = Counter()
    ips: set[str] = set()
    total_requests = 0

    for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = LOG_PATTERN.match(line)
        if match is None:
            continue
        total_requests += 1
        ips.add(match.group("ip"))
        paths[match.group("path")] += 1

    assert paths, "test fixture contains no valid request records"
    highest_count = max(paths.values())
    top_path = min(path for path, count in paths.items() if count == highest_count)
    return {
        "total_requests": total_requests,
        "unique_ips": len(ips),
        "top_path": top_path,
    }


def load_report() -> dict:
    assert REPORT_PATH.is_file(), "missing required artifact: /app/report.json"
    try:
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise AssertionError("/app/report.json is not valid JSON") from error
    return report


def test_criterion_1_report_schema():
    """Criterion 1: report.json is a valid object with the exact required schema."""
    report = load_report()

    assert isinstance(report, dict), "report must be a JSON object"
    assert set(report) == {"total_requests", "unique_ips", "top_path"}, (
        "report must contain exactly total_requests, unique_ips, and top_path"
    )
    assert type(report["total_requests"]) is int, "total_requests must be an integer"
    assert type(report["unique_ips"]) is int, "unique_ips must be an integer"
    assert isinstance(report["top_path"], str), "top_path must be a string"


def test_criterion_2_total_requests():
    """Criterion 2: total_requests equals the valid request-record count."""
    assert load_report()["total_requests"] == expected_report()["total_requests"]


def test_criterion_3_unique_ips():
    """Criterion 3: unique_ips equals the distinct valid-record client count."""
    assert load_report()["unique_ips"] == expected_report()["unique_ips"]


def test_criterion_4_top_path():
    """Criterion 4: top_path uses request frequency and the stated tie-break."""
    assert load_report()["top_path"] == expected_report()["top_path"]
