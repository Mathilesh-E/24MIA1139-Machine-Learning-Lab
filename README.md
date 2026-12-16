# 24MIA1139 – Machine Learning Lab

**Student:** Mathilesh E  
**Register number:** 24MIA1139  
**Topic:** Few-shot class structure – exploratory data analysis

This repository contains the dataset setup and EDA workspace for Omniglot, miniImageNet, CUB-200-2011 and Dry Bean.

## Repository layout

```
data/
  Omniglot/
  miniImageNet/
  CUB-200-2011/
  Dry-Bean/
notebooks/
reports/
src/
requirements.txt
```

## Download datasets

From the repository root, create a Python environment, install dependencies and run:

```bash
python -m pip install -r requirements.txt
python src/download_datasets.py
```

The script downloads/extracts datasets into `data/`. miniImageNet images are distributed separately from the CSV split metadata; follow the printed manual download step if automatic retrieval is unavailable.

## GitHub storage note

Large image collections are not committed to Git. The `data/` directories and dataset instructions are tracked; the actual image files are downloaded locally by the script. This avoids GitHub's 100 MB per-file limit and keeps the repository manageable.

## Reproducibility

Use a fixed random seed of 42 where a new stratified train/test split is required. Respect supplied predefined splits where appropriate. Run notebooks from top to bottom and retain outputs for submission.

## Dataset references

- Omniglot: https://github.com/brendenlake/omniglot
- miniImageNet: Vinyals et al., *Matching Networks for One Shot Learning* (2016).
- CUB-200-2011: Wah et al., *The Caltech-UCSD Birds-200-2011 Dataset* (2011).
- Dry Bean: UCI Machine Learning Repository, dataset ID 602.

Dataset files remain subject to their original terms. This repository does not claim ownership of the datasets.
