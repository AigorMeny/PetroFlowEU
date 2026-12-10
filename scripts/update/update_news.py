#!/usr/bin/env python3
"""Pobiera najnowsze nagłówki o ropie, paliwach i OPEC z kanałów RSS (Google News, zawężone do serwisów)
i zapisuje news.json. Uruchamiane codziennie przez GitHub Actions."""
import json, re, sys, html, urllib.request, urllib.parse, datetime
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEEDS = [
    ('Reuters',   'site:reuters.com (oil OR OPEC OR diesel OR gasoline OR "fuel prices")', 'en-US', 'US', 'US:en'),
    ('AP',        'site:apnews.com (oil OR OPEC OR diesel OR gasoline OR "fuel prices")', 'en-US', 'US', 'US:en'),
    ('Bloomberg', 'site:bloomberg.com (oil OR OPEC OR diesel OR gasoline OR crude)', 'en-US', 'US', 'US:en'),
    ('e-petrol', 'site:e-petrol.pl', 'pl', 'PL', 'PL:pl'),
    ('WNP', 'site:wnp.pl (ropa OR paliwa OR Orlen OR OPEC OR benzyna OR diesel)', 'pl', 'PL', 'PL:pl'),
    ('Business Insider', 'site:businessinsider.com.pl (paliwa OR ropa OR OPEC OR Orlen OR benzyna OR diesel)', 'pl', 'PL', 'PL:pl'),
    ('PAP',       '(site:pap.pl OR site:biznes.pap.pl) (paliwa OR ropa OR OPEC OR Orlen OR benzyna OR diesel)', 'pl', 'PL', 'PL:pl'),
]
PER_SOURCE = 6
MAX_AGE_DAYS = 14

def tag_for(t):
    x = t.lower()
    if 'opec' in x: return 'OPEC'
    if any(k in x for k in ('stacj', 'ceny paliw', 'orlen', 'pump', 'gasoline price', 'fuel price')): return 'Paliwa'
    if any(k in x for k in ('import', 'export', 'eksport', 'shipment', 'tanker', 'tankow')): return 'Handel'
    return 'Ropa'

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 PetroFlowEU-news-bot'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    items = []
    for src, q, hl, gl, ceid in FEEDS:
        url = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': q + ' when:7d', 'hl': hl, 'gl': gl, 'ceid': ceid})
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:
            print('BŁĄD', src, e, file=sys.stderr); continue
        got = []
        for it in root.iter('item'):
            title = html.unescape(it.findtext('title') or '').strip()
            title = re.sub(r'\s+[-–]\s+[^-–]{2,40}$', '', title)  # usuń " - Reuters"
            link = (it.findtext('link') or '').strip()
            try: dt = parsedate_to_datetime(it.findtext('pubDate'))
            except Exception: continue
            if (now - dt).days > MAX_AGE_DAYS or not title or not link: continue
            got.append((dt, title, link))
        got.sort(reverse=True)
        for dt, title, link in got[:PER_SOURCE]:
            items.append({'src': src, 'tag': tag_for(title), 'date': dt.strftime('%d.%m.%Y'), 'title': title, 'url': link, 'ts': dt.isoformat()})
    if not items:
        print('Brak pozycji - zostawiam poprzedni news.json', file=sys.stderr); return
    items.sort(key=lambda i: i['ts'], reverse=True)
    json.dump({'updated': now.strftime('%d.%m.%Y %H:%M UTC'), 'items': items}, open('news.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('zapisano', len(items), 'pozycji')

if __name__ == '__main__':
    main()
