#!/usr/bin/env python3
"""
Powerplay Windsor - World Juniors (2027 IIHF World Junior Championship, Edmonton and Red Deer).

Writes data/wjc.json, read by wjc.html (the WJC tab of the National Hub):
  games  every game from the IIHF's game centre (scores, status, groups, medal round)
  news   World Juniors headlines from Google News (Canadian edition)

Runs on GitHub Actions every 5 minutes (.github/workflows/wjc.yml) from Dec. 24 to Jan. 7.
Standard library only. If a source fails, the last good copy is kept.
"""

import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

TOURNAMENT = 781   # the IIHF's id for the 2027 World Junior Championship
SCHEDULE = 'https://game-center-api.iihf.com/game-center/tournaments/%d/schedule' % TOURNAMENT
STANDINGS = 'https://game-center-api.iihf.com/game-center/tournaments/%d/standings' % TOURNAMENT
NEWS = ('https://news.google.com/rss/search?q=%22world+juniors%22+OR+%22world+junior+championship%22+when:3d'
        '&hl=en-CA&gl=CA&ceid=CA:en')
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'wjc.json')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
      'Accept': 'application/json, text/xml, */*', 'Origin': 'https://www.iihf.com', 'Referer': 'https://www.iihf.com/'}
LAST_DAY = datetime(2027, 1, 7, tzinfo=timezone.utc)   # stop updating after the tournament


def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def load_old():
    try:
        with open(OUT, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def games():
    j = json.loads(get(SCHEDULE).decode('utf-8'))
    out = []
    for g in j.get('games', []):
        out.append({k: g.get(k) for k in ('number', 'dateTime', 'stage', 'group', 'venue', 'homeTeamCode', 'guestTeamCode',
                                           'status', 'homeScore', 'guestScore', 'overtime', 'shootout', 'period', 'gameTime', 'clock')
                    if g.get(k) is not None})
    return out, j.get('phase')


def standings():
    try:
        j = json.loads(get(STANDINGS).decode('utf-8'))
        return j.get('groups') or []
    except Exception:
        return []


def news():
    root = ET.fromstring(get(NEWS))
    items = []
    for it in root.iter('item'):
        title = (it.findtext('title') or '').strip()
        src = (it.findtext('source') or '').strip()
        if src and title.endswith(' - ' + src):
            title = title[: -len(' - ' + src)].strip()
        try:
            t = parsedate_to_datetime(it.findtext('pubDate')).astimezone(timezone.utc).isoformat()
        except Exception:
            t = None
        link = (it.findtext('link') or '').strip()
        if not title or not link:
            continue
        # junior hockey only: skip other "world junior" sports
        if re.search(r'curling|ringette|baseball|softball|basketball|soccer|football|volleyball|lacrosse|rugby|skating|ski', title, re.I):
            continue
        items.append({'title': title, 'source': src, 'url': link, 'time': t})
    seen, uniq = set(), []
    for x in sorted(items, key=lambda x: x['time'] or '', reverse=True):
        k = re.sub(r'\W+', '', x['title'].lower())[:60]
        if k in seen:
            continue
        seen.add(k)
        uniq.append(x)
    return uniq[:30]


def main():
    now = datetime.now(timezone.utc)
    if now > LAST_DAY and '--force' not in sys.argv:
        print('Tournament is over; nothing to do.')
        return
    old = load_old()
    data = {'tournament': 'IIHF World Junior Championship 2027', 'where': 'Edmonton and Red Deer, Alta.',
            'dates': 'Dec. 26, 2026 - Jan. 5, 2027'}
    try:
        data['games'], data['phase'] = games()
    except Exception as e:
        print('schedule failed:', e)
        data['games'], data['phase'] = old.get('games', []), old.get('phase')
    data['groups'] = standings() or old.get('groups', [])
    try:
        data['news'] = news() or old.get('news', [])
    except Exception as e:
        print('news failed:', e)
        data['news'] = old.get('news', [])
    same = {k: v for k, v in old.items() if k != 'updated'} == data
    if same:
        print('No changes.')
        return
    data['updated'] = now.isoformat()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print('Wrote', len(data['games']), 'games,', len(data['news']), 'headlines')


if __name__ == '__main__':
    main()
