"""Read only the file selected at startup. Reopen to handle rotation."""
import hashlib
from pathlib import Path
from core import LIMIT, report


class Watch:
    def __init__(self, path):
        self.path = Path(path)

    def read(self, previous=''):
        if not self.path.is_file() or self.path.is_symlink():
            raise ValueError('Select a regular log file')
        with self.path.open('rb') as source:
            raw = source.read(LIMIT+1)
        digest = hashlib.sha256(raw).hexdigest()
        if digest == previous:
            return {'unchanged': True}
        return dict(report(raw), digest=digest, name=self.path.name)

