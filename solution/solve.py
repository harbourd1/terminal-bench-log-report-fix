import json
import re
from collections import Counter
from pathlib import Path


LOG_PATTERN = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[[^]]+\]\s+"(?P<method>\S+)\s+(?P<path>\S+)\s+HTTP/[^\"]+"'
)


def main() -> None:
    paths: Counter[str] = Counter()
    ips: set[str] = set()
    total_requests = 0

    for line in Path("/app/access.log").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = LOG_PATTERN.match(line)
        if match is None:
            continue
        total_requests += 1
        ips.add(match.group("ip"))
        paths[match.group("path")] += 1

    if not paths:
        raise ValueError("access.log contains no valid request records")

    highest_count = max(paths.values())
    top_path = min(path for path, count in paths.items() if count == highest_count)

    report = {
        "total_requests": total_requests,
        "unique_ips": len(ips),
        "top_path": top_path,
    }
    Path("/app/report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
