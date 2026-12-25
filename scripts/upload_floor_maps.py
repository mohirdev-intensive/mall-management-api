#!/usr/bin/env python3
"""Uploads docs/maps/qavat-1..5.svg through the Django admin of a LOCAL server (for testing)
and links the shops to the maps by filling their "Zone ID".

It works like a person in the browser: logs in to /admin/, opens each floor's form and saves it
with the SVG attached, so the admin's permissions and the SVG check are tested too.
Missing floors are created. Run it again any time: the maps are simply replaced.
Each shop gets a free zone of its own floor's map; a Zone ID that already exists in that map is kept.

    python3 scripts/upload_floor_maps.py                 # asks for the admin login
    ADMIN_USERNAME=... ADMIN_PASSWORD=... python3 scripts/upload_floor_maps.py
"""

import getpass
import http.cookiejar
import os
import re
import sys
import urllib.request
import uuid
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urlsplit

BASE = os.environ.get('ADMIN_URL', 'http://localhost:8000').rstrip('/')
MAPS = Path(__file__).resolve().parent.parent / 'docs' / 'maps'

# Names for floors that do not exist yet: uz latin, uz cyrillic, russian, english.
# Floor N of the building is stored as number N-1 (0 = ground), like seed_demo does.
NAMES = {
    1: ('1-qavat', '1-қават', '1 этаж', 'Ground floor'),
    2: ('2-qavat', '2-қават', '2 этаж', 'First floor'),
    3: ('3-qavat', '3-қават', '3 этаж', 'Second floor'),
    4: ('4-qavat', '4-қават', '4 этаж', 'Third floor'),
    5: ('5-qavat', '5-қават', '5 этаж', 'Fourth floor'),
}


class Form(HTMLParser):
    """Collects what a browser would send back when the admin form is saved."""

    def __init__(self, html):
        super().__init__()
        self.fields = []  # (name, value)
        self.options = {}  # select name -> list of values
        self._select = self._textarea = None
        self._selected = []
        self._multiple = False
        self._text = []
        self._inside = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'form' and (a.get('id') or '').endswith(('_form', '-form')) and a.get('id') != 'logout-form':
            self._inside = True
        if not self._inside:
            return
        name = a.get('name')
        if tag == 'input' and name:
            kind = a.get('type', 'text')
            if kind in ('file', 'submit', 'button') or (kind in ('checkbox', 'radio') and 'checked' not in a):
                return
            self.fields.append((name, a.get('value', 'on' if kind == 'checkbox' else '')))
        elif tag == 'textarea':
            self._textarea, self._text = name, []
        elif tag == 'select':
            self._select, self._selected, self._multiple = name, [], 'multiple' in a
            self.options[name] = []
        elif tag == 'option' and self._select:
            self.options[self._select].append(a.get('value', ''))
            if 'selected' in a:
                self._selected.append(a.get('value', ''))

    def handle_data(self, data):
        if self._textarea:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == 'textarea' and self._textarea:
            # Django puts one newline right after <textarea>; browsers drop it too.
            self.fields.append((self._textarea, ''.join(self._text).removeprefix('\n')))
            self._textarea = None
        elif tag == 'select' and self._select:
            values = self._selected if self._multiple else self._selected[-1:] or ['']
            self.fields.extend((self._select, value) for value in values)
            self._select = None
        elif tag == 'form':
            self._inside = False


opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(url, data=None, content_type='application/x-www-form-urlencoded'):
    """Return (final url, html)."""
    headers = {'Content-Type': content_type, 'Referer': url} if data else {}
    with opener.open(urllib.request.Request(url, data=data, headers=headers), timeout=30) as response:
        return response.geturl(), response.read().decode()


def multipart(fields, file_field, path):
    boundary = uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
             for name, value in fields]
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{path.name}"\r\n'
                 f'Content-Type: image/svg+xml\r\n\r\n'.encode() + path.read_bytes() + b'\r\n')
    parts.append(f'--{boundary}--\r\n'.encode())
    return b''.join(parts), f'multipart/form-data; boundary={boundary}'


def errors(html):
    found = re.findall(r'<ul class="errorlist[^"]*"[^>]*>(.*?)</ul>', html, re.S)
    return ' | '.join(re.sub(r'<[^>]+>', ' ', item).strip() for item in found) or 'no error text on the page'


def log_in():
    username = os.environ.get('ADMIN_USERNAME') or input('Admin username: ')
    password = os.environ.get('ADMIN_PASSWORD') or getpass.getpass('Admin password: ')
    url = f'{BASE}/admin/login/?next=/admin/'
    form = dict(Form(fetch(url)[1]).fields)
    form.update(username=username, password=password)
    final, html = fetch(url, urlencode(form).encode())
    if '/login/' in final:
        sys.exit(f'Login failed (is this a mall admin account?): {errors(html)}')
    if '/2fa/' in final:
        if 'Skaner ishlamasa' in html:  # the QR page of core/two_factor.html
            sys.exit('Two-factor login is not set up for this account: sign in to /admin/ in a browser first.')
        form = dict(Form(html).fields)
        form['code'] = os.environ.get('ADMIN_OTP') or input('6-digit code from the authenticator app: ')
        final, html = fetch(final, urlencode(form).encode())
        if '/2fa/' in final:
            sys.exit('Wrong code.')


def existing_floors():
    """Floor number -> change page URL, read from the admin's floor list."""
    html = fetch(f'{BASE}/admin/core/floor/')[1]
    rows = re.findall(r'class="field-number[^"]*"><a href="([^"]+/change/)[^"]*">(-?\d+)</a>', html)
    return {int(number): BASE + href for href, number in rows}


def upload(floor, url):
    path = MAPS / f'qavat-{floor}.svg'
    form = Form(fetch(url or f'{BASE}/admin/core/floor/add/')[1])
    fields = dict(form.fields)
    if url is None:  # a new floor: fill the required fields
        url = f'{BASE}/admin/core/floor/add/'
        malls = [value for value in form.options['mall'] if value]
        if not malls:
            sys.exit('There is no mall yet: create one in /admin/ (or run seed_demo).')
        fields.update(mall=malls[0], number=str(floor - 1), order=str(floor - 1), is_published='on')
        for suffix, name in zip(('uz_lat', 'uz_cyr', 'ru', 'en'), NAMES[floor]):
            fields[f'name_{suffix}'] = fields[f'description_{suffix}'] = name
    body, content_type = multipart(fields.items(), 'map_svg', path)
    final, html = fetch(url, body, content_type)
    if final != f'{BASE}/admin/core/floor/':  # the admin goes back to the list only on success
        print(f'FAIL {path.name}: {errors(html)}')
        return False
    print(f'OK   {path.name} -> floor number {floor - 1}')
    return True


def fill_zone_ids(floor, floor_url):
    """Give every shop on this floor a zone that exists in the floor's map."""
    zones = re.findall(r'id="(shop-[a-z0-9_-]+)"', (MAPS / f'qavat-{floor}.svg').read_text())
    floor_id = floor_url.rstrip('/').split('/')[-2]
    html = fetch(f'{BASE}/admin/core/shop/?floor__id__exact={floor_id}&all=')[1]
    urls = [BASE + href for href in re.findall(r'class="field-name_uz_lat"><a href="([^"?]+/change/)', html)]
    names = dict(zip(urls, re.findall(r'class="field-name_uz_lat"><a href="[^"]+">([^<]*)</a>', html)))
    forms = {url: Form(fetch(url)[1]).fields for url in urls}
    taken, waiting = set(), []
    for url, fields in forms.items():
        zone = dict(fields)['zone_id']
        if zone in zones and zone not in taken:
            taken.add(zone)
        else:
            waiting.append(url)
    free = [zone for zone in zones if zone not in taken]
    failed = max(len(waiting) - len(free), 0)
    if failed:
        print(f'FAIL floor {floor}: {failed} shops have no free zone on the map')
    for url, zone in zip(waiting, free):
        fields = forms[url]
        name, old = unescape(names[url]), dict(fields)['zone_id']
        body = urlencode([(key, zone if key == 'zone_id' else value) for key, value in fields]).encode()
        final, html = fetch(url, body)
        if final != f'{BASE}/admin/core/shop/':
            failed += 1
            print(f'FAIL {name}: {errors(html)}')
        else:
            print(f'OK   floor {floor}: {name} -> {zone}' + (f' (was {old})' if old else ''))
    print(f'     floor {floor}: {len(urls)} shops, {len(taken)} already linked')
    return not failed


def main():
    if urlsplit(BASE).hostname not in ('localhost', '127.0.0.1'):
        sys.exit(f'This is a test tool for a local server only, not {BASE}.')
    missing = [n for n in NAMES if not (MAPS / f'qavat-{n}.svg').exists()]
    if missing:
        sys.exit('Maps not found, run: python3 scripts/make_floor_maps.py')
    log_in()
    floors = existing_floors()
    results = [upload(n, floors.get(n - 1)) for n in NAMES]
    print(f'{sum(results)}/{len(results)} maps uploaded. Check: {BASE}/api/v1/floors/')
    floors = existing_floors()
    results += [fill_zone_ids(n, floors[n - 1]) for n in NAMES if n - 1 in floors]
    sys.exit(0 if all(results) else 1)


if __name__ == '__main__':
    main()
