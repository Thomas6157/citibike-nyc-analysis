"""Rebuild the daily Citi Bike series from official January-June 2025 archives."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import urllib.request
import zipfile
import pandas as pd


def download_month(month, cache_dir):
    """Input: month and cache folder. Output: validated local ZIP path."""
    name = f"2025{month:02d}-citibike-tripdata.zip"
    path = cache_dir / name
    if path.exists() and zipfile.is_zipfile(path):
        return path
    temporary = path.with_suffix('.part')
    url = 'https://s3.amazonaws.com/tripdata/' + name
    print('Downloading', name, flush=True)
    with urllib.request.urlopen(url, timeout=90) as response, temporary.open('wb') as target:
        while block := response.read(4 * 1024 * 1024):
            target.write(block)
    if not zipfile.is_zipfile(temporary):
        raise ValueError(f'Invalid ZIP: {name}')
    temporary.replace(path)
    print('Downloaded', name, flush=True)
    return path


def count_month(path, month):
    """Input: monthly archive and month. Outputs: daily counts and audit dictionary.

    Use only departures within the archive's calendar month, remove duplicate
    ride IDs within that month, and retain all durations and location values.
    """
    start = pd.Timestamp(2025, month, 1)
    end = start + pd.offsets.MonthBegin(1)
    daily = pd.Series(0, index=pd.date_range(start, end - pd.Timedelta(days=1)), dtype='int64')
    seen = set()
    raw = missing = outside = duplicates = 0
    with zipfile.ZipFile(path) as archive:
        files = [name for name in archive.namelist()
                 if name.lower().endswith('.csv') and '__MACOSX' not in name]
        if not files:
            raise ValueError(f'No CSV files in {path}')
        for name in files:
            with archive.open(name) as source:
                for chunk in pd.read_csv(source, usecols=['ride_id', 'started_at'], chunksize=200000):
                    raw += len(chunk)
                    dates = pd.to_datetime(chunk.started_at, format='mixed', errors='coerce')
                    missing += int(dates.isna().sum())
                    selected = dates.ge(start) & dates.lt(end)
                    outside += int((dates.notna() & ~selected).sum())
                    keep = []
                    for index, ride_id in chunk.loc[selected, 'ride_id'].items():
                        if ride_id in seen:
                            duplicates += 1
                        else:
                            seen.add(ride_id)
                            keep.append(index)
                    counts = dates.loc[keep].dt.normalize().value_counts()
                    daily = daily.add(counts, fill_value=0).astype('int64')
    audit = dict(month=f'2025-{month:02d}', raw_rows=raw, invalid_start=missing,
                 outside_month=outside, duplicate_ids=duplicates,
                 retained_trips=int(daily.sum()), days=len(daily),
                 zero_count_days=int(daily.eq(0).sum()))
    assert raw == missing + outside + duplicates + int(daily.sum())
    print(audit, flush=True)
    return daily.rename_axis('date').reset_index(name='trip_count'), audit


def main():
    """Download six months and save the complete daily history.

    Input: none; uses the official January-June 2025 archive URLs.
    Output: daily CSV and monthly audit JSON in data/; cached archives in cache/.
    """
    base = Path(__file__).resolve().parent
    cache = base / 'cache'
    output = base / 'data'
    cache.mkdir(exist_ok=True)
    output.mkdir(exist_ok=True)
    tables, audits = [], []
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {m: pool.submit(download_month, m, cache) for m in range(1, 7)}
        for month in range(1, 7):
            table, audit = count_month(jobs[month].result(), month)
            tables.append(table)
            audits.append(audit)
            # Checkpoints allow completed months to be inspected during execution.
            pd.concat(tables, ignore_index=True).to_csv(output / 'daily_trips_2025_H1.csv', index=False)
            (output / 'monthly_audit.json').write_text(json.dumps(audits, indent=2))
    result = pd.concat(tables, ignore_index=True)
    assert len(result) == 181 and result.date.nunique() == 181
    assert result.trip_count.gt(0).all()
    print('COMPLETE:', len(result), 'days;', int(result.trip_count.sum()), 'trips', flush=True)


if __name__ == '__main__':
    main()
