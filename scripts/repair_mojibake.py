#!/usr/bin/env python3
"""Repair mojibake in large SQL dump using ftfy if available, otherwise a best-effort heuristic.
Saves output to <original>.fixed.sql and keeps original backup.
"""
import sys
from pathlib import Path
import shutil

FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('docker/init-db/01-initial-data.sql')
OUT = FILE.with_suffix('.fixed.sql')
BACKUP = FILE.with_suffix(FILE.suffix + '.mojibake.bak')

print('Repair script for', FILE)
if not FILE.exists():
    print('File not found')
    sys.exit(1)

shutil.copy2(FILE, BACKUP)
print('Backup saved to', BACKUP)

text = FILE.read_text(encoding='utf-8', errors='replace')

try:
    import ftfy
    print('ftfy available, attempting automatic fix...')
    fixed = ftfy.fix_text(text)
    # Check if fixed reduces occurrences of weird glyphs
    def score(s):
        return sum(s.count(tok) for tok in ['├', 'Ã', 'Â', 'Ô', '┐', '└', '┬'])
    before = score(text)
    after = score(fixed)
    print(f'Problem tokens before: {before}, after: {after}')
    fixed_path = OUT
    fixed_path.write_text(fixed, encoding='utf-8')
    print('Wrote fixed file to', fixed_path)
    if after < before:
        print('ftfy reduced mojibake tokens; please inspect the fixed file.')
    else:
        print('ftfy did not improve token count; attempting fallback heuristic...')
        raise Exception('ftfy no improvement')
except Exception as e:
    print('ftfy not available or failed:', e)
    print('Running fallback heuristic: try decode-encode passes to repair double-encodes')
    lines = text.splitlines()
    repaired_lines = []
    for line in lines:
        if any(tok in line for tok in ['├', 'Ô', 'Â', 'Ã', '┐']):
            # try some fixes
            tried = None
            # method A: interpret as latin-1 then decode as utf-8
            try:
                a = line.encode('latin-1').decode('utf-8')
                if any(ch in a for ch in 'áéíóúÁÉÍÓÚñÑ'):
                    tried = a
            except Exception:
                pass
            if tried is None:
                # method B: bytes -> utf-8 -> latin1 -> utf-8
                try:
                    b = line.encode('utf-8', errors='replace').decode('latin-1', errors='replace')
                    if any(ch in b for ch in 'áéíóúÁÉÍÓÚñÑ'):
                        tried = b
                except Exception:
                    pass
            if tried is None:
                # leave original
                repaired_lines.append(line)
            else:
                repaired_lines.append(tried)
        else:
            repaired_lines.append(line)
    repaired = '\n'.join(repaired_lines)
    OUT.write_text(repaired, encoding='utf-8')
    print('Wrote heuristic-fixed file to', OUT)

print('Repair script finished. Inspect', OUT, 'then replace original and recreate DB volume as needed.')
