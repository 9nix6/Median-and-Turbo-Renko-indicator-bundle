"""Fail when a tracked file is not on the public allowlist (indicators#31).

This repository is the public SDK. The bar-building engine, the licensing code and the Trade Panel includes live in a
private repository, in the same MQL5/Include/AZ-INVEST tree this one mirrors, so the boundary has to be checked by a
machine: every tracked file must match a pattern in tools/public-paths.txt, and none may match NEVER below.

Run:  python3 tools/check_public_paths.py
"""
import fnmatch
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST = REPO_ROOT / "tools" / "public-paths.txt"

# Names of private-line files and of built artefacts. They fail even if someone widens the allowlist to a folder
# that would otherwise cover them.
NEVER = [
    "*/Locks.mqh", "*/IL.mqh", "*/LicenceStateCodes.mqh", "*/PacketHandler.mqh", "*/CustomBarController.mqh",
    "*/CustomBarProcessor*.mqh", "*/CustomSymbol*.mqh", "*/TickData.mqh", "*/TradeTracker.mqh",
    "*/mt4io_dll_import.mqh", "*/Risk.mqh", "*/NewsMonitor.mqh", "*/AccountMonitor.mqh", "*/MQLMarketHack.mqh",
    "*.dll", "*.ex4", "*.ex5", "*.algo", "*.ilproj",
]


def read_patterns(path=ALLOWLIST):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def matches(path, pattern):
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2])
    return fnmatch.fnmatchcase(path, pattern)


def findings(files, patterns):
    """[(path, reason)] for every file that is not allowed."""
    bad = []
    for f in files:
        if any(fnmatch.fnmatchcase(f, n) for n in NEVER):
            bad.append((f, "private-line file or built artefact"))
        elif not any(matches(f, p) for p in patterns):
            bad.append((f, "not in tools/public-paths.txt"))
    return bad


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=REPO_ROOT, capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def main():
    bad = findings(tracked_files(), read_patterns())
    for path, why in bad:
        print(f"{path}: {why}")
    if bad:
        print("\nThis repository is the public SDK. If the file is meant to be public, add it to tools/public-paths.txt")
        print("in the same pull request; if it comes from the private engine, it must not be committed here.")
        return 1
    print("every tracked file is on the public allowlist.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
