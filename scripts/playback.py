"""Read-only, aggregate playback measurements for static ViewPie v0.1.1 walls."""
import argparse
import json
from pathlib import Path
import re
import statistics
import subprocess
import time


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def invocation():
    return command("systemctl", "show", "viewpie", "--value", "-p", "InvocationID")


def summarize(rows, start, end, count):
    reports = []
    report = None
    for row in rows:
        text = row["MESSAGE"]
        if not isinstance(text, str):
            continue
        if text.startswith("--- last "):
            stamp = int(row["__MONOTONIC_TIMESTAMP"]) / 1e6
            report = None
            if start <= stamp <= end:
                report = dict(time=stamp, decoded=[], shown={}, skipped={}, errors=[], commits=[])
                reports.append(report)
        if report is None:
            continue
        m = re.search(r": decoded ([\d.]+) fps\s+errors=(\d+)", text)
        if m:
            report["decoded"].append(float(m[1]))
            report["errors"].append(int(m[2]))
        m = re.search(r"viewport (\d+) .*: presented ([\d.]+) fps\s+skipped=(\d+)", text)
        if m:
            report["shown"][m[1]] = float(m[2])
            report["skipped"][m[1]] = int(m[3])
        m = re.search(r"([\d.]+) commits/s", text)
        if m:
            report["commits"].append(float(m[1]))

    if len(reports) < 2:
        raise ValueError("Need at least two complete reports.")
    first = reports[0]
    for r in reports:
        if (len(r["decoded"]) != count or len(r["shown"]) != count
                or r["shown"].keys() != first["shown"].keys() or len(r["commits"]) != 1):
            raise ValueError("Incomplete report or unsupported wall layout.")
    skipped = 0
    frames = 0
    for prev, curr in zip(reports, reports[1:]):
        elapsed = curr["time"] - prev["time"]
        if not 8 <= elapsed <= 12:
            raise ValueError("Unexpected interval. Check service continuity.")
        frames += elapsed * sum(curr["decoded"])
        for index, value in curr["skipped"].items():
            delta = value - prev["skipped"][index]
            if delta < 0:
                raise ValueError("Skip counter reset.")
            skipped += delta
    return dict(seconds=round(reports[-1]["time"] - first["time"], 1),
                skips=skipped, estimated_skip_percent=round(100 * skipped / frames, 2) if frames else None,
                minimum_presented_fps=min(min(r["shown"].values()) for r in reports[1:]),
                minimum_commits_per_second=min(r["commits"][0] for r in reports[1:]),
                highest_error_counter=max(max(r["errors"]) for r in reports))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feeds", type=int, required=True)
    parser.add_argument("--seconds", type=int, default=130)
    args = parser.parse_args()
    if not 1 <= args.feeds <= 16 or not 30 <= args.seconds <= 600:
        parser.error("Use 1–16 feeds and 30–600 seconds.")
    token = invocation()
    if not re.fullmatch("[0-9a-f]{32}", token):
        raise ValueError("No active player invocation.")
    temps, flags = [], []
    start = time.monotonic()
    while time.monotonic() - start < args.seconds:
        temps.append(int(Path("/sys/class/thermal/thermal_zone0/temp").read_text()) / 1000)
        flags.append(int(command("vcgencmd", "get_throttled").split("=")[1], 16))
        time.sleep(4)
    end = time.monotonic()
    if invocation() != token:
        raise ValueError("Player restarted during measurement.")
    data = command("journalctl", "-b", "_SYSTEMD_INVOCATION_ID=" + token,
                   "-n", "5000", "--no-pager", "-o", "json")
    result = summarize(map(json.loads, data.splitlines()), start, end, args.feeds)
    result.update(mean_c=round(statistics.mean(temps), 1), peak_c=round(max(temps), 1),
                  soft_limit_samples=sum(bool(v & 8) for v in flags), samples=len(flags),
                  undervoltage_samples=sum(bool(v & 1) for v in flags))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
