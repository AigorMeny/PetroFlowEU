#!/usr/bin/env python3
"""Odchudza duży plik IEA MODS: zostawia kraje europejskie, lata 2019-2025
i tylko kolumny z kodami (bez opisów, flag i metadanych).

Użycie:
    python shrink_mods.py plik_wejsciowy.csv plik_wyjsciowy.csv
Wejście może być też .zip (z jednym plikiem CSV w środku).
Wymaga tylko Pythona 3 (bez dodatkowych bibliotek).
"""
import csv
import io
import sys
import zipfile

EUROPE = {
    'ALBANIA', 'AUSTRIA', 'BELARUS', 'BELGIUM', 'BOSNIAHERZ', 'BULGARIA', 'CROATIA', 'CYPRUS', 'CZECH',
    'DENMARK', 'ESTONIA', 'FINLAND', 'FRANCE', 'GERMANY', 'GREECE', 'HUNGARY', 'ICELAND', 'IRELAND',
    'ITALY', 'KOSOVO', 'LATVIA', 'LITHUANIA', 'LUXEMBOURG', 'LUXEMBOU', 'MALTA', 'MOLDOVA', 'MONTENEGRO',
    'NETHERLANDS', 'NETHLAND', 'NORTHMACED', 'FYROM', 'NORWAY', 'POLAND', 'PORTUGAL', 'ROMANIA', 'SERBIA',
    'SLOVAKIA', 'SLOVENIA', 'SPAIN', 'SWEDEN', 'SWITZERLAND', 'SWITLAND', 'UK', 'UKRAINE', 'TURKIYE',
}
YEAR_FROM, YEAR_TO = 2019, 2025
DROP = {'DATASET_ID', 'DATASET_NAME', 'QUALIFIER', 'CONF_STATUS', 'DECIMALS'}


def open_input(path):
    if path.lower().endswith('.zip'):
        z = zipfile.ZipFile(path)
        name = [n for n in z.namelist() if n.lower().endswith('.csv')][0]
        return io.TextIOWrapper(z.open(name), encoding='utf-8-sig', newline='')
    return open(path, encoding='utf-8-sig', newline='')


def main(src, dst):
    with open_input(src) as f, open(dst, 'w', encoding='utf-8', newline='') as o:
        r = csv.reader(f)
        head = next(r)
        keep = [i for i, h in enumerate(head) if h == h.upper() and h not in DROP]
        ci = head.index('COUNTRY')
        ti = head.index('TIME_PERIOD')
        w = csv.writer(o)
        w.writerow([head[i] for i in keep])
        total = kept = 0
        for row in r:
            total += 1
            if row[ci] not in EUROPE:
                continue
            try:
                y = int(row[ti][:4])
            except ValueError:
                continue
            if YEAR_FROM <= y <= YEAR_TO:
                w.writerow([row[i] for i in keep])
                kept += 1
    print('Gotowe: zostawiono %d z %d wierszy -> %s' % (kept, total, dst))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
