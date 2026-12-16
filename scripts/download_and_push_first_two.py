#!/usr/bin/env python3
"""Download Omniglot and miniImageNet into data/ and push them with Git LFS.

Run from the repository root:
    python scripts/download_and_push_first_two.py

Prerequisites:
    git, git-lfs, Python 3.9+
    pip install gdown requests

The script downloads the official Omniglot image archives and the commonly
used miniImageNet Google Drive archive. miniImageNet access/availability may
depend on the upstream Drive file. Large files are tracked with Git LFS.
"""
from pathlib import Path
import subprocess
import sys
import zipfile
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OMNI = DATA / "Omniglot" / "raw"
MINI = DATA / "miniImageNet" / "raw"

OMNIGLOT_URLS = {
    "images_background.zip":
        "https://raw.githubusercontent.com/brendenlake/omniglot/master/python/images_background.zip",
    "images_evaluation.zip":
        "https://raw.githubusercontent.com/brendenlake/omniglot/master/python/images_evaluation.zip",
}
# Widely used miniImageNet archive; upstream availability/permissions can change.
MINI_DRIVE_ID = "0B3Irx3uQNoBMQ1FlNXJsZUdYWEE"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def download(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size > 0:
        print(f"Already downloaded: {destination.relative_to(ROOT)}")
        return
    print(f"Downloading {destination.name} ...")
    with requests.get(url, stream=True, timeout=(30, 120)) as response:
        response.raise_for_status()
        with destination.open("wb") as out:
            for chunk in response.iter_content(1024 * 1024):
                if chunk:
                    out.write(chunk)


def main():
    if not (ROOT / ".git").exists():
        raise SystemExit("Run this script from a cloned Git repository.")
    for executable in ("git", "git-lfs"):
        try:
            subprocess.run([executable, "--version"], check=True,
                           stdout=subprocess.DEVNULL)
        except (OSError, subprocess.CalledProcessError):
            raise SystemExit(f"{executable} is required. Install Git LFS first.")

    run("git", "lfs", "install")
    run("git", "lfs", "track", "*.zip")
    run("git", "lfs", "track", "*.tar.gz")
    run("git", "lfs", "track", "*.tgz")

    for filename, url in OMNIGLOT_URLS.items():
        download(url, OMNI / filename)

    # Download miniImageNet archive from Google Drive using gdown.
    try:
        import gdown
    except ImportError:
        raise SystemExit("Install gdown first: python -m pip install gdown")
    MINI.mkdir(parents=True, exist_ok=True)
    mini_archive = MINI / "miniImageNet.zip"
    if not mini_archive.exists():
        print("Downloading miniImageNet from its Google Drive source ...")
        # Use the ID-based API: gdown 6.x removed the older fuzzy argument.
        result = gdown.download(id=MINI_DRIVE_ID, output=str(mini_archive),
                                quiet=False)
        if not result or not mini_archive.exists() or mini_archive.stat().st_size < 1024:
            raise SystemExit(
                "miniImageNet download did not complete. The Drive source may "
                "be unavailable or require permission; obtain an authorized "
                "copy and place it at data/miniImageNet/raw/miniImageNet.zip."
            )

    # Validate archives before staging them.
    for archive in [*(OMNI / name for name in OMNIGLOT_URLS), mini_archive]:
        try:
            with zipfile.ZipFile(archive) as zf:
                bad = zf.testzip()
                if bad:
                    raise RuntimeError(f"Corrupt member {bad}")
        except zipfile.BadZipFile:
            raise SystemExit(f"Invalid ZIP archive: {archive}")

    run("git", "add", ".gitattributes", "data/Omniglot/raw", "data/miniImageNet/raw")
    status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                            capture_output=True, text=True, check=True).stdout
    if not status.strip():
        print("No new dataset files to commit.")
        return
    run("git", "commit", "-m", "Add Omniglot and miniImageNet datasets via Git LFS")
    run("git", "push", "origin", "main")
    print("Push completed. Verify the files on the GitHub repository page.")


if __name__ == "__main__":
    main()
