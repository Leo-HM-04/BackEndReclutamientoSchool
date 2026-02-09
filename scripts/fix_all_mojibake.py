#!/usr/bin/env python3
import psycopg2, ftfy
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
django.setup()
from django.conf import settings
DB = settings.DATABASES['default']
conn = psycopg2.connect(host=DB.get('HOST','db'), dbname=DB.get('NAME'), user=DB.get('USER'), password=DB.get('PASSWORD'))
# conn defined from Django settings

BAD_TOKENS = ['├','Ô','ÔÇ','Ã','Â','┤','ª','â','â€“','â€”','Ã©','Ã¡','Ã­','Ã±','├▒','├│','├║','├®']

def bad_count(s):
    return sum(s.count(tok) for tok in BAD_TOKENS)

# conn already created from Django settings DB credentials
cur = conn.cursor()
cur.execute("SELECT table_name, column_name FROM information_schema.columns WHERE table_schema='public' AND data_type IN ('character varying','text')")
cols = cur.fetchall()
updated_total = 0
for table, column in cols:
    # check if table has an 'id' column
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name=%s AND column_name='id'", (table,))
    has_id = cur.fetchone() is not None
    q = f"SELECT {('id' if has_id else 'ctid')}, {column} FROM {table} WHERE {column} LIKE %s OR {column} LIKE %s OR {column} LIKE %s"
    try:
        cur.execute(q, ('%├%','%Ô%','%â%'))
    except Exception:
        continue
    rows = cur.fetchall()
    for pk, val in rows:
        if not val or not isinstance(val, str):
            continue
        orig = val
        best = orig
        best_metric = (bad_count(orig), -sum(1 for ch in orig if ord(ch)>127))
        candidates = []
        try:
            candidates.append(ftfy.fix_text(orig))
        except Exception:
            pass
        try:
            candidates.append(ftfy.fix_encoding(orig))
        except Exception:
            pass
        for a,b in [('utf-8','latin1'),('latin1','utf-8'),('cp1252','utf-8')]:
            try:
                t = orig.encode(a).decode(b)
                candidates.append(t)
                try:
                    candidates.append(ftfy.fix_text(t))
                except Exception:
                    pass
            except Exception:
                pass
        # try simple replacements for common sequences
        repls = {
            '├│': 'ó', '├▒':'ñ', '├®':'é', '├¡':'í', '├¢':'á', 'ÔÇô':' - ', 'ÔÇ»':'"', 'Ã±':'ñ'
        }
        tmp = orig
        for a,b in repls.items():
            tmp = tmp.replace(a,b)
        if tmp != orig:
            candidates.append(tmp)
        for candidate in candidates:
            m = (bad_count(candidate), -sum(1 for ch in candidate if ord(ch)>127))
            if m < best_metric:
                best_metric = m
                best = candidate
        if best != orig:
            if has_id:
                cur.execute(f"UPDATE {table} SET {column} = %s WHERE id = %s", (best, pk))
            else:
                cur.execute(f"UPDATE {table} SET {column} = %s WHERE ctid = %s", (best, pk))
            updated_total += 1
    conn.commit()
print('UPDATED_TOTAL', updated_total)
cur.close()
conn.close()
