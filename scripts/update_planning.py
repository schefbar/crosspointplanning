import csv
import io
import json
import re
import time
import socket
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

BASE = (
    'https://docs.google.com/spreadsheets/d/e/'
    '2PACX-1vRTYluFo_WOc2ecG4dcbucgVvSbEIBpo9MPfRpdTtoOkUXgiakyPEBIQeu0pnR8fCzQHIezZcvM5H1K/'
    'pub?gid={gid}&single=true&output=csv'
)

GIDS = ['1607361045', '1930233167']

OUT = Path(__file__).resolve().parents[1] / 'planning.json'

MONTHS = (
    'januari februari maart april mei juni juli augustus '
    'september oktober november december'
).split()

MAX_RETRIES = 3
TIMEOUT = 90
RETRY_DELAY = 10


def date_valid(s):
    s = s.strip().lower()
    return (
        bool(re.search(
            r'\b\d{1,2}\s+(?:' + '|'.join(MONTHS) + r')\s+20\d{2}\b',
            s
        ))
        or bool(re.fullmatch(r'\d{1,2}[-/]\d{1,2}[-/]20\d{2}', s))
    )


def download_csv(gid):
    url = BASE.format(gid=gid)

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(
                f'Tabblad {gid}: downloadpoging '
                f'{attempt}/{MAX_RETRIES}',
                flush=True
            )

            req = urllib.request.Request(
                url,
                headers={
                    'User-Agent': 'Mozilla/5.0 KerkPlanner/1.0',
                    'Cache-Control': 'no-cache'
                }
            )

            with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
                text = response.read().decode('utf-8-sig')

            if text.lstrip().lower().startswith(('<!doctype', '<html')):
                raise RuntimeError(
                    f'Tabblad {gid} leverde HTML in plaats van CSV'
                )

            if not text.strip():
                raise RuntimeError(
                    f'Tabblad {gid} leverde een leeg CSV-bestand'
                )

            print(f'Tabblad {gid}: download geslaagd', flush=True)
            return text

        except (
            TimeoutError,
            socket.timeout,
            urllib.error.URLError,
            urllib.error.HTTPError,
            ConnectionError
        ) as error:

            print(
                f'Tabblad {gid}: poging {attempt} mislukt: {error}',
                flush=True
            )

            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f'Tabblad {gid} kon na {MAX_RETRIES} '
                    f'pogingen niet worden opgehaald'
                ) from error

            print(
                f'Nieuwe poging over {RETRY_DELAY} seconden...',
                flush=True
            )
            time.sleep(RETRY_DELAY)

    raise RuntimeError(f'Download tabblad {gid} mislukt')


items = []
labels_all = []

for gid in GIDS:

    text = download_csv(gid)

    data = list(csv.reader(io.StringIO(text)))

    header_idx = next(
        (
            i for i, row in enumerate(data[:20])
            if any('datum' in c.lower() for c in row)
            and any('soort dienst' in c.lower() for c in row)
        ),
        None
    )

    if header_idx is None:
        raise RuntimeError(
            f'Tabblad {gid}: kolomkoppen Datum en Soort dienst niet gevonden'
        )

    header = [x.strip() for x in data[header_idx]]
    top = data[header_idx - 1] if header_idx > 0 else []

    labels = []

    for i, name in enumerate(header):
        label = (
            name
            or (top[i].strip() if i < len(top) else '')
            or f'Kolom {i + 1}'
        )

        if label in labels:
            label = f'{label} ({i + 1})'

        labels.append(label)

    for label in labels:
        if label not in labels_all:
            labels_all.append(label)

    date_idx = next(
        i for i, x in enumerate(header)
        if 'datum' in x.lower()
    )

    count = 0

    for raw in data[header_idx + 1:]:

        if date_idx >= len(raw):
            continue

        if not date_valid(raw[date_idx]):
            continue

        item = {
            label: (raw[i].strip() if i < len(raw) else '')
            for i, label in enumerate(labels)
        }

        item['Datum'] = raw[date_idx].strip()

        items.append(item)
        count += 1

    if not count:
        raise RuntimeError(
            f'Tabblad {gid} bevat geen herkenbare diensten'
        )

    print(f'Tabblad {gid}: {count} diensten', flush=True)


# Verwijder uitsluitend volledig identieke records.
# Meerdere diensten op dezelfde datum blijven behouden.

unique = []
seen = set()

for item in items:

    key = json.dumps(
        item,
        sort_keys=True,
        ensure_ascii=False
    )

    if key not in seen:
        unique.append(item)
        seen.add(key)

items = unique


# Schrijf de planning pas weg als beide tabbladen
# succesvol zijn verwerkt.

output = {
    'updatedAt': datetime.now(timezone.utc).isoformat(),
    'columns': labels_all,
    'diensten': items
}

OUT.write_text(
    json.dumps(
        output,
        ensure_ascii=False,
        indent=2
    ) + '\n',
    encoding='utf-8'
)

print(
    f'{len(items)} diensten succesvol bijgewerkt',
    flush=True
)
