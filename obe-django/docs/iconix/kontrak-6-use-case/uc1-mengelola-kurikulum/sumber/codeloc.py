"""Cari nomor baris kode dan tes secara otomatis, supaya tabel jejak selalu cocok dengan kode terbaru."""
import re
from pathlib import Path

ROOT = Path('/Users/zoemohamed/project/research-system/obe-django')
_cache = {}


def _lines(rel):
    if rel not in _cache:
        _cache[rel] = (ROOT / rel).read_text(encoding='utf-8').splitlines()
    return _cache[rel]


def line(rel, pattern, n=1, after=0):
    """Nomor baris (mulai 1) kemunculan ke-n `pattern` (teks biasa) setelah baris `after`."""
    hit = 0
    for i, text in enumerate(_lines(rel), start=1):
        if i <= after:
            continue
        if pattern in text:
            hit += 1
            if hit == n:
                return i
    raise LookupError(f'{rel}: pola tidak ditemukan: {pattern!r} (ke-{n})')


def block(rel, start, end=None, end_after_start=True):
    """'a–b' dari baris pola start sampai pola end (end dicari setelah start)."""
    a = line(rel, start)
    if end is None:
        return f'{a}'
    b = line(rel, end, after=a - 1 if end_after_start else 0)
    return f'{a}–{b}' if b != a else f'{a}'


def func(rel, name):
    """Rentang baris fungsi: dari dekorator/def sampai baris isi terakhir sebelum baris berikutnya di kolom 0."""
    lines = _lines(rel)
    d = line(rel, f'def {name}(')
    a = d
    while a > 1 and lines[a - 2].startswith('@'):
        a -= 1
    b = d
    for i in range(d, len(lines)):  # i = indeks 0-based baris setelah def
        text = lines[i]
        if text and not text[0].isspace():
            break
        if text.strip():
            b = i + 1
    return f'{a}–{b}'


def test(name):
    """'Kelas.test_x (tests.py:baris)'."""
    rel = 'obe/tests.py'
    cls, meth = name.split('.')
    c = line(rel, f'class {cls}(')
    m = line(rel, f'def {meth}(', after=c)
    return f'`{cls}.{meth}` (tests.py:{m})'


def within(rel, fn, start, end=None, n=1):
    """Seperti block(), tetapi pencarian dimulai dari awal fungsi `fn` (pola tidak harus unik di berkas)."""
    base = line(rel, f'def {fn}(')
    a = line(rel, start, n=n, after=base - 1)
    if end is None:
        return f'{a}'
    b = line(rel, end, after=a - 1)
    return f'{a}–{b}' if b != a else f'{a}'
