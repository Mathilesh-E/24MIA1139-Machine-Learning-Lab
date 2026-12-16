#!/usr/bin/env python3
"""Download and prepare datasets under data/. Run from repository root:
python src/download_datasets.py
Large image datasets require several GB of free disk space.
"""
from pathlib import Path
import subprocess
import sys
import urllib.request
import zipfile
import tarfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def download(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size:
        print(f"Already downloaded: {destination}")
        return
    print(f"Downloading {url}")
    urllib.request.urlretrieve(url, destination)


def extract_zip(archive, destination):
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(destination)


def prepare_omniglot():
    folder = DATA / "Omniglot"
    raw = folder / "raw"
    base = "https://github.com/brendenlake/omniglot/raw/master/python"
    for split in ("images_background", "images_evaluation"):
        archive = raw / f"{split}.zip"
        target = folder / split
        download(f"{base}/{split}.zip", archive)
        if not target.exists() or not any(target.iterdir()):
            extract_zip(archive, target)
    print("Omniglot download/extraction complete.")


def prepare_miniimagenet():
    folder = DATA / "miniImageNet"
    raw = folder / "raw"
    base = "https://raw.githubusercontent.com/yaoyao-liu/mini-imagenet-tools/master/csv_files"
    for name in ("train.csv", "val.csv", "test.csv"):
        try:
            download(f"{base}/{name}", raw / name)
        except Exception as exc:
            print(f"Could not fetch {name}: {exc}")
    print("\nminiImageNet images are a separate download from the split CSVs.")
    print("Get the image archive from the dataset source referenced in the")
    print("Matching Networks / miniImageNet documentation and extract to:")
    print(f"  {folder / 'images'}")


def prepare_cub():
    folder = DATA / "CUB-200-2011"
    archive = folder / "raw" / "CUB_200_2011.tgz"
    download("https://data.caltech.edu/records/65de6-vp158/files/CUB_200_2011.tgz", archive)
    extracted = folder / "raw" / "CUB_200_2011"
    if not extracted.exists():
        with tarfile.open(archive, "r:gz") as tf:
            tf.extractall(folder / "raw", filter="data")
    print("CUB-200-2011 download/extraction complete.")


def prepare_dry_bean():
    try:
        from ucimlrepo import fetch_ucirepo
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "ucimlrepo"])
        from ucimlrepo import fetch_ucirepo
    dataset = fetch_ucirepo(id=602)
    frame = dataset.data.features.join(dataset.data.targets)
    output = DATA / "Dry-Bean" / "raw" / "Dry_Bean_Dataset.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    print(f"Dry Bean saved to {output} ({len(frame)} rows).")


if __name__ == "__main__":
    prepare_omniglot()
    prepare_miniimagenet()
    prepare_cub()
    prepare_dry_bean()
    print("\nDataset setup finished. Review each dataset README for source notes.")
