from pathlib import Path

for path in Path('sources/raw').glob('*\\_summary.txt'):
    target = Path(str(path).replace('\\_', '_'))
    if target.exists():
        print('duplicate', path, target)
        path.unlink()
    else:
        path.rename(target)
