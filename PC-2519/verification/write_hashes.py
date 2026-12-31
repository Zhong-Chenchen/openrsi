"""Hash the delivered numerical inputs, outputs, and attribution files."""
import hashlib
from pathlib import Path


def main():
    files=sorted(Path('results').rglob('*.npz'))
    files+=sorted(p for p in Path('sources/pc8619').iterdir() if p.is_file())
    files+=[Path('results/closure_audit.png')]
    with Path('results/SHA256SUMS.txt').open('w') as out:
        for p in files:
            h=hashlib.sha256()
            with p.open('rb') as f:
                for chunk in iter(lambda:f.read(1024*1024),b''):
                    h.update(chunk)
            out.write(h.hexdigest()+'  '+p.as_posix()+'\n')
    print('Wrote hashes for',len(files),'files')

if __name__=='__main__': main()
