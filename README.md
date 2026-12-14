# PM2.5 Anomaly series: method comparison and articles

Companion repository to
[spatiotemporal-air-quality-anomaly-detection](https://github.com/NoPlasticWaste/spatiotemporal-air-quality-anomaly-detection).
It holds two things:

1. **New comparison code** that reads the notebook outputs of the main repository and compares the anomaly
   detection methods (agreement, parameter sensitivity, fit of assumptions). The main repository is never changed.
2. **Six articles** for [vienvlab.com](https://vienvlab.com), one per subfolder of `web/`.

## Ground rules for the comparison

- There is no ground truth (no station is proven faulty), so no method is called the most accurate. What is
  compared is agreement (Jaccard index, Cohen's kappa), sensitivity to parameters, and fit of each method's
  assumptions to PM2.5 data.
- Methods flag different units (hours or stations). All results are converted to one unit, for example the share
  of flagged hours per station, before comparing. The conversion itself is reported, because it changes results.
- Article numbers come only from notebook output, never from notes.

## Articles

| Folder | Menu title | Page title | Slug | Source notebooks (main repo) |
|---|---|---|---|---|
| `web/01-data-preparation/` | PM2.5 Anomaly #1 · Data Preparation | Preparing PM2.5 Station Data for Anomaly Detection | `pm2-5-anomaly-1-data-preparation` | 01, 02 |
| `web/02-spatial/` | PM2.5 Anomaly #2 · Spatial | Detecting Suspicious PM2.5 Data: Spatial Methods | `pm2-5-anomaly-2-spatial` | 03, 06, 09, 12 |
| `web/03-multivariate/` | PM2.5 Anomaly #3 · Multivariate | Detecting Suspicious PM2.5 Data: Multivariate Methods | `pm2-5-anomaly-3-multivariate` | 04, 07, 10, 11 |
| `web/04-value-patterns/` | PM2.5 Anomaly #4 · Value Patterns | Detecting Suspicious PM2.5 Data: Value-Pattern Methods | `pm2-5-anomaly-4-value-patterns` | 05, 08 |
| `web/05-consensus-tests/` | PM2.5 Anomaly #5 · Consensus & Tests | Agreement, Parameter Sensitivity and Assumption Fit of Unsupervised Anomaly Detectors for PM2.5 Station Data | `pm2-5-anomaly-5-consensus-tests` | A, B, C |
| `web/06-key-findings/` | PM2.5 Anomaly #6 · Key Findings | Which Stations Report Suspicious PM2.5 Data, and How Strong Is the Evidence | `pm2-5-anomaly-6-key-findings` | A, B, C + comparison |

Each subfolder is a complete article: its `article.json` and its own `figures/`, `maps/` and `tables/`.
Paths inside `article.json` are relative to that subfolder, and a file may not be shared between subfolders
(copy it instead; the export notebook does this).

## Structure

```
data/raw/            private, ignored by git (see data/raw/README.md)
data/processed/      small aggregated tables produced by the comparison (public)
notebooks/
  comparison.ipynb   method comparison, reads the main repository's outputs
  export_web.ipynb   writes figures, maps and tables into web/<article>/
scripts/check_web.py checks every article folder with the website's build rules
web/<article>/       one folder per article, copied to vienvlab.com at build time
```

The notebooks expect the main repository next to this one:

```
Documents/
  spatiotemporal-air-quality-anomaly-detection/
  pm25-anomaly-comparison/
```

## Run it

Python 3.11 or newer:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/check_web.py                     # all articles
python scripts/check_web.py 02-spatial          # one article
```

`check_web.py` fails while an article still has `TODO` placeholders. That is deliberate: an unfinished article
cannot be published by accident.

## Publish

1. Commit, push, and tag: `git tag v1.0 && git push origin v1.0`
2. In the `vienvlab` repository, add the finished articles to `articles.config.json` and push:

```json
  { "slug": "pm2-5-anomaly-1-data-preparation", "repo": "NoPlasticWaste/pm25-anomaly-comparison", "ref": "v1.0", "path": "web/01-data-preparation" },
  { "slug": "pm2-5-anomaly-2-spatial", "repo": "NoPlasticWaste/pm25-anomaly-comparison", "ref": "v1.0", "path": "web/02-spatial" },
  { "slug": "pm2-5-anomaly-3-multivariate", "repo": "NoPlasticWaste/pm25-anomaly-comparison", "ref": "v1.0", "path": "web/03-multivariate" },
  { "slug": "pm2-5-anomaly-4-value-patterns", "repo": "NoPlasticWaste/pm25-anomaly-comparison", "ref": "v1.0", "path": "web/04-value-patterns" },
  { "slug": "pm2-5-anomaly-5-consensus-tests", "repo": "NoPlasticWaste/pm25-anomaly-comparison", "ref": "v1.0", "path": "web/05-consensus-tests" },
  { "slug": "pm2-5-anomaly-6-key-findings", "repo": "NoPlasticWaste/pm25-anomaly-comparison", "ref": "v1.0", "path": "web/06-key-findings" }
```

Articles can be published one at a time; titles without an entry show "In preparation".
