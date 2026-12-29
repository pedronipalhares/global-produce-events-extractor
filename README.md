# Global · Produce events

Build a timeline of supply disruptions and recalls. A reported event does not establish the volume of produce affected.

**Fresh produce** · Python 3.11 · [Portfolio index](https://github.com/pedronipalhares/br-slaughter-ibge-extractor/tree/portfolio)

> **Download verified** · The live run produced 8 local file(s) and passed the runner’s output checks. This confirms retrieval at test time. It does not establish that every historical period is complete.

## Data and method

**Source** — `api.fda.gov`, `data.bts.gov`, `hts.usitc.gov`, `www.federalregister.gov`

1. [global_produce_events](extractors/global_produce_events.py) → `GLOBAL_PRODUCE_RECALLS.csv`, `GLOBAL_PRODUCE_RECALLS_STATUS.csv`, `GLOBAL_PRODUCE_REGULATIONS.csv` and additional files.

**Implementation guide** — [`fetch_recalls()`](extractors/global_produce_events.py#L14) · [`fetch_regulations()`](extractors/global_produce_events.py#L35) · [`fetch_tariffs()`](extractors/global_produce_events.py#L51) · [`fetch_border()`](extractors/global_produce_events.py#L63) · [`run()`](extractors/global_produce_events.py#L71)

## Installation

Use an isolated environment. The commands below use macOS or Linux.

```sh
git clone https://github.com/pedronipalhares/global-produce-events-extractor.git
cd global-produce-events-extractor
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Access and configuration

The code does not require an API key. Access remains subject to the source provider’s terms and availability.

## Run and verify

```sh
python -m unittest -v
python run.py --check
python run.py
```

The tests load the source modules with outbound connections disabled and check local file writes, empty results, path containment and log redaction. The second command prints the [execution plan](source.json) without downloading data. The final command runs the pipeline.

## Outputs

Look under `datasets/`. The runner checks for populated files and reports how many were written during this run. A prior file can remain available when the source has no update. Check observation dates before using it.

| File or pattern | Fields and units |
| --- | --- |
| `GLOBAL_PRODUCE_RECALLS.csv` | `DATE`, `EVENT_ID`, `RECALL_NUMBER`, `COMPANY`, `PRODUCT`, `REASON`, `CLASSIFICATION`, `STATUS`, `DISTRIBUTION`, `PUBLISHED_DATE`, `EVENT_COUNT`, `SOURCE`, `RETRIEVED_AT` |
| `GLOBAL_PRODUCE_RECALLS_STATUS.csv` | `DATASET`, `STATUS`, `ROWS`, `FIRST_DATE`, `LAST_DATE`, `CHECKED_AT`, `SOURCE`, `NOTE` |
| `GLOBAL_PRODUCE_REGULATIONS.csv` | `DATE`, `DOCUMENT_NUMBER`, `TERM`, `TITLE`, `TYPE`, `ABSTRACT`, `URL`, `EVENT_COUNT`, `SOURCE`, `RETRIEVED_AT` |
| `GLOBAL_PRODUCE_REGULATIONS_STATUS.csv` | `DATASET`, `STATUS`, `ROWS`, `FIRST_DATE`, `LAST_DATE`, `CHECKED_AT`, `SOURCE`, `NOTE` |
| `US_AVOCADO_TARIFF_SNAPSHOTS.csv` | `DATE`, `HTS_CODE`, `DESCRIPTION`, `GENERAL_RATE_TEXT`, `SPECIAL_RATE_TEXT`, `OTHER_RATE_TEXT`, `ADDITIONAL_DUTIES_TEXT`, `SNAPSHOT_COUNT`, `SOURCE`, `RETRIEVED_AT` |
| `US_AVOCADO_TARIFF_SNAPSHOTS_STATUS.csv` | `DATASET`, `STATUS`, `ROWS`, `FIRST_DATE`, `LAST_DATE`, `CHECKED_AT`, `SOURCE`, `NOTE` |
| `US_MEXICO_BORDER_TRUCKS_MONTHLY.csv` | `DATE`, `PORT`, `PORT_CODE`, `MEASURE`, `TRUCKS`, `SOURCE`, `RETRIEVED_AT` |
| `US_MEXICO_BORDER_TRUCKS_MONTHLY_STATUS.csv` | `DATASET`, `STATUS`, `ROWS`, `FIRST_DATE`, `LAST_DATE`, `CHECKED_AT`, `SOURCE`, `NOTE` |

## Inspect a result

Run this from the repository root after a successful refresh.

```python
from pathlib import Path

import pandas as pd

files = sorted(Path("datasets").glob("GLOBAL_PRODUCE_RECALLS.csv"))
if not files:
    raise FileNotFoundError("Check the download summary and available products.")
frame = pd.read_csv(files[0], low_memory=False)
print(files[0].name, frame.shape)
print(frame.columns.tolist())
print(frame.tail(5).to_string(index=False))
```

## Troubleshooting and reproducibility

- **Access error** — Check the provider’s availability and your access rights. For HTTP 429, wait before retrying. Keep certificate verification enabled.
- **Empty or changed output** — Compare the source release with the expected fields above. Review the parser before filling gaps or treating missing values as zero.
- **Revision history** — Archive dated copies outside Git and record the retrieval date and source release. Re-running the same query can revise prior periods.

The repository tracks code and declared reference files. Credentials, local inputs, downloaded data, logs and virtual environments stay out of Git. Review the original provider’s terms before sharing derived data.
