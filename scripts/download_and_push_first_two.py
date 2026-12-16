#!/usr/bin/env python3
"""Download Omniglot and miniImageNet into data/ and push them with Git LFS.

Run from the repository root:
    python scripts/download_and_push_first_two.py

Prerequisites:
    git, git-lfs, Python 3.9+
    pip install requests

The script downloads the official Omniglot image archives and a public
Hugging Face-hosted miniImageNet archive. Review the upstream dataset terms
before using or redistributing the images. Large files are tracked with Git LFS.
"""
from pathlib import Path
import subprocess
import zipfile
import tarfile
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
# Public miniImageNet archive mirror (3.07 GB). The upstream dataset is derived
# from ImageNet; observe the original non-commercial research/education terms.
MINI_URL = "https://huggingface.co/datasets/iLearn-Lab/NeurIPS25-VTFSL/resolve/main/miniImageNet.tar.gz"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def download(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size > 0:
        print(f"Already downloaded: {destination.relative_to(ROOT)}")
        return
    print(f"Downloading {destination.name} ...")
    partial = destination.with_suffix(destination.suffix + ".part")
    try:
        with requests.get(url, stream=True, timeout=(30, 120)) as response:
            response.raise_for_status()
            with partial.open("wb") as out:
                for chunk in response.iter_content(1024 * 1024):
                    if chunk:
                        out.write(chunk)
        partial.replace(destination)
    except Exception:
        partial.unlink(missing_ok=True)
        raise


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

    # Download miniImageNet from a public Hugging Face-hosted archive.
    MINI.mkdir(parents=True, exist_ok=True)
    mini_archive = MINI / "miniImageNet.tar.gz"
    download(MINI_URL, mini_archive)

    # Validate Omniglot ZIPs and the miniImageNet TAR.GZ before staging.
    for archive in (OMNI / name for name in OMNIGLOT_URLS):
        try:
            with zipfile.ZipFile(archive) as zf:
                bad = zf.testzip()
                if bad:
                    raise RuntimeError(f"Corrupt member {bad}")
        except zipfile.BadZipFile:
            raise SystemExit(f"Invalid ZIP archive: {archive}")

    try:
        with tarfile.open(mini_archive, "r:gz") as tf:
            tf.getmembers()
    except (tarfile.TarError, OSError) as exc:
        raise SystemExit(f"Invalid miniImageNet TAR.GZ archive: {exc}")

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
