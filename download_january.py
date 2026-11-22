"""Download and extract the January source CSVs required by the notebook."""
from pathlib import Path
import shutil
import zipfile
from build_daily_history import download_month


def main():
    """Input: none. Output: January CSV files in the project's data directory."""
    base = Path(__file__).resolve().parent
    cache, data = base / 'cache', base / 'data'
    cache.mkdir(exist_ok=True)
    data.mkdir(exist_ok=True)
    archive_path = download_month(1, cache)
    count = 0
    with zipfile.ZipFile(archive_path) as archive:
        for name in archive.namelist():
            filename = Path(name).name
            if ('__MACOSX' in name or not filename.startswith('202501-citibike-tripdata_')
                    or not filename.endswith('.csv')):
                continue
            # Use only a basename, never an archive-provided directory path.
            with archive.open(name) as source, (data / filename).open('wb') as target:
                shutil.copyfileobj(source, target)
            print('Extracted:', filename)
            count += 1
    if not count:
        raise ValueError('No January trip CSV parts found in the archive.')
    print(f'Ready: {count} CSV files in {data}')


if __name__ == '__main__':
    main()
