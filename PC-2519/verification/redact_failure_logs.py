"""Preserve raw local failure logs and redact local paths in shareable copies."""
from pathlib import Path


def main():
    raw=Path('.private/raw-logs');raw.mkdir(parents=True,exist_ok=True)
    for name in ('strong256.log','weak256.log','strong384.log','independent.log'):
        path=Path('results')/name
        original=raw/name
        if not original.exists():
            original.write_bytes(path.read_bytes())
        text=original.read_text()
        text=text.replace(str(Path.cwd()),'<workspace>').replace(str(Path.home()),'<home>')
        path.write_text(text)
        print('Preserved raw and redacted shareable copy:',name)


if __name__=='__main__': main()
