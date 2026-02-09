#!/usr/bin/env python3
import sys
import shutil
from pathlib import Path

FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('docker/init-db/01-initial-data.sql')
BACKUP = FILE.with_suffix(FILE.suffix + '.bak')
OUT = FILE.with_name(FILE.stem + '.utf8' + FILE.suffix)

print(f"File: {FILE}")
if not FILE.exists():
    print("File not found")
    sys.exit(1)

# Backup
shutil.copy2(FILE, BACKUP)
print(f"Backup created: {BACKUP}")

# Read raw bytes
data = FILE.read_bytes()

# Try decode as utf-8
try:
    text_utf8 = data.decode('utf-8')
    # Heuristic: detect common mojibake sequences
    mojibake_tokens = ['Ã', 'Â', '\u00ef\u00bf\u00bd', 'Ã¡', 'Ã©', 'Ã­', 'Ã³', 'Ãº', 'Ã±']
    if any(tok in text_utf8 for tok in mojibake_tokens):
        raise UnicodeDecodeError('utf-8', b'', 0, 1, 'contains mojibake tokens')
    print('File already valid UTF-8 with no obvious mojibake tokens')
    OUT.write_text(text_utf8, encoding='utf-8')
    print(f'Wrote copy to {OUT}')
    sys.exit(0)
except Exception as e:
    print('UTF-8 decode detected issues or mojibake; trying cp1252...')

# Try cp1252
try:
    text_cp = data.decode('cp1252')
    # Quick sanity checks
    print('Decoded with cp1252; scanning for typical sequences...')
    # Count problematic sequences that are fixed by this conversion
    original_sample = shutil.which('head')
    OUT.write_text(text_cp, encoding='utf-8')
    print(f'Wrote converted UTF-8 file to {OUT}')
    # Show preview of before/after for sample lines containing accented words
    def preview_bytes(b):
        s = b.decode('utf-8', errors='replace')
        for line in s.splitlines():
            if any(x in line for x in ['An', 'Evaluac', 'Administraci', 'GestiÃ³n', 'Ã', 'Â']):
                print('>>', line)
                break
    print('\nPreview of converted content (first line with accents):')
    for i,line in enumerate(text_cp.splitlines()[:200]):
        if any(ch in line for ch in ['á','é','í','ó','ú','ñ','Á','É','Í','Ó','Ú','Ñ']):
            print('  ', line.strip())
            break
except Exception as e:
    print('Failed to decode with cp1252:', e)
    # Try latin-1
    try:
        text_l1 = data.decode('latin-1')
        OUT.write_text(text_l1, encoding='utf-8')
        print(f'Wrote converted file (latin-1) to {OUT}')
    except Exception as e2:
        print('All decodes failed:', e2)
        sys.exit(1)

print('Conversion complete. Please inspect the file and, if satisfied, replace the original file with the converted one and recreate the database volume to reinitialize.')
