"""Tag statis dengan penanda versi berbasis waktu ubah berkas.

Server pengembangan Django mengirim aset tanpa ETag, sehingga browser bisa
memegang salinan lama setelah CSS diubah -- gejalanya halaman tampil tanpa
gaya sampai cache dibersihkan manual. Menempelkan mtime pada URL membuat
setiap perubahan berkas menghasilkan URL baru, jadi salinan lama tidak
pernah terpakai lagi.
"""
from pathlib import Path
from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()


@register.simple_tag
def static_v(path):
    url = static(path)
    berkas = finders.find(path)
    if berkas:
        try:
            return f'{url}?v={int(Path(berkas).stat().st_mtime)}'
        except OSError:
            # Berkas hilang saat dibaca: kembalikan URL polos, jangan gagalkan
            # seluruh halaman hanya karena penanda versi.
            pass
    return url


@register.simple_tag
def sort_dir(sort_now, key, dir_now):
    """Arah berikutnya untuk tautan urut pada kolom ``key``.

    Kolom yang sedang diurut membalik arah saat diklik lagi; kolom lain
    selalu mulai menaik, karena itu yang diharapkan saat berpindah kolom.
    """
    if sort_now == key:
        return 'asc' if dir_now == 'desc' else 'desc'
    return 'asc'
