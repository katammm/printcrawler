# printcrawler

Metadata extraction and directory crawling for Scienion print run output.

`printcrawler` crawls a print run directory and builds a structured
catalog of every file in it: what type of file it is, its path,
timestamps, and the metadata encoded in its filename. It does not read
file content.

## Install (development)

```bash
pip install -e .
```

## Usage

```python
from printcrawler import PrintRun

run = PrintRun("path/to/print103")
print(len(run.files))

df = run.to_df()
df.head()
```

## Tests

```bash
pytest
```
