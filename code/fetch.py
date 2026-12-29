"""Download the DWD 1-minute precipitation files used in this note (40 stations, May-Oct, 2021-2025).

usage: python fetch.py <data_dir>     (<data_dir> must contain stations_picked.json)
"""
import sys, urllib.request, time, pathlib, calendar, json, hashlib

EXPECTED = 'fc8520718215b49ce8535259aa933ff5e904a76b2d1c8913021de6f764e60bd7'
B = 'https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/1_minute/precipitation/historical'
data = pathlib.Path(sys.argv[1]); out = data / 'raw'; out.mkdir(exist_ok=True)
pick = json.loads((data / 'stations_picked.json').read_text())['picked']
miss = []
for s in pick:
    for y in range(2021, 2026):
        for m in range(5, 11):
            name = f'1minutenwerte_nieder_{s}_{y}{m:02d}01_{y}{m:02d}{calendar.monthrange(y, m)[1]}_hist.zip'
            f = out / name
            if f.exists():
                continue
            for attempt in (1, 2):
                try:
                    f.write_bytes(urllib.request.urlopen(f'{B}/{y}/{name}', timeout=60).read()); break
                except urllib.error.HTTPError as e:
                    if e.code == 429:
                        print('429 stop'); sys.exit(3)
                    miss.append([name, e.code]); break
                except Exception as e:
                    if attempt == 2:
                        miss.append([name, str(e)[:80]])
                    time.sleep(5)
            time.sleep(0.1)
h = hashlib.sha256()
for f in sorted(out.iterdir()):
    h.update(f.name.encode() + hashlib.sha256(f.read_bytes()).digest())
digest = h.hexdigest()
(data / 'fetch.json').write_text(json.dumps({'files': len(list(out.iterdir())), 'missing': miss, 'combined_sha256': digest}, indent=1))
print('files', len(list(out.iterdir())), 'missing', len(miss))
print('combined sha256', digest, 'matches the note' if digest == EXPECTED else 'DIFFERS from the note (DWD may have revised files)')
