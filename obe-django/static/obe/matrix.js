/* Penyempurnaan tabel matriks: pencarian dan saringan status berjalan
 * seketika di layar, tanpa memuat ulang halaman.
 *
 * Ini LAPISAN TAMBAHAN, bukan pengganti. Penyaringan yang sama sudah ada di
 * sisi server, sehingga halaman tetap berfungsi penuh saat JavaScript mati
 * atau gagal dimuat. Skrip hanya membuatnya terasa langsung.
 */
(function () {
  const tools = document.querySelector('[data-matrix-tools]');
  const table = document.querySelector('[data-matrix-table]');
  if (!tools || !table) return;

  const search = tools.querySelector('input[name="q"]');
  const buttons = Array.from(tools.querySelectorAll('[data-status]'));
  const rows = Array.from(table.querySelectorAll('tbody tr[data-search]'));
  const ringkasan = document.querySelector('[data-matrix-summary]');
  const kosong = document.querySelector('[data-matrix-empty]');
  const total = rows.length;
  let status = tools.dataset.status || '';

  // Tombol kirim dan tautan reset hanya dibutuhkan tanpa JavaScript.
  tools.querySelectorAll('[data-nojs-only]').forEach(function (el) { el.hidden = true; });
  const clear = tools.querySelector('[data-matrix-clear]');

  function terapkan() {
    const kunci = search ? search.value.trim().toLowerCase() : '';
    let tampil = 0, lulus = 0, tidak = 0;
    rows.forEach(function (row) {
      const cocokTeks = !kunci || row.dataset.search.indexOf(kunci) !== -1;
      const gagal = row.dataset.gap === '1';
      if (cocokTeks) { if (gagal) tidak++; else lulus++; }
      const cocokStatus = !status || (status === 'tidak') === gagal;
      const tampilkan = cocokTeks && cocokStatus;
      row.hidden = !tampilkan;
      if (tampilkan) {
        tampil++;
        const no = row.querySelector('[data-matrix-no]');
        if (no) no.textContent = tampil;
      }
    });

    buttons.forEach(function (btn) {
      const nilai = btn.dataset.status;
      const aktif = nilai === status;
      btn.classList.toggle('is-on', aktif);
      btn.classList.toggle('is-fail', aktif && nilai === 'tidak');
      if (aktif) btn.setAttribute('aria-current', 'true');
      else btn.removeAttribute('aria-current');
      const angka = btn.querySelector('b');
      if (angka) {
        angka.textContent = nilai === 'lulus' ? lulus : nilai === 'tidak' ? tidak : lulus + tidak;
      }
    });

    if (ringkasan) {
      ringkasan.textContent = (tampil === total)
        ? total + ' mahasiswa'
        : tampil + ' dari ' + total + ' mahasiswa';
    }
    if (kosong) {
      kosong.hidden = tampil !== 0;
      if (tampil === 0) {
        const bagian = [];
        if (status) bagian.push('berstatus ' + (status === 'tidak' ? 'tidak lulus' : 'lulus'));
        if (kunci) bagian.push('yang cocok dengan pencarian “' + search.value.trim() + '”');
        kosong.textContent = 'Tidak ada mahasiswa ' + bagian.join(' ') + '. '
          + 'Dari ' + total + ' mahasiswa pada filter ini, ' + lulus + ' lulus dan '
          + tidak + ' tidak lulus pada pencarian ini.';
      }
    }
    if (clear) clear.hidden = !kunci && !status;

    // URL ikut diperbarui supaya memuat ulang halaman tidak membuang
    // saringan, dan tautannya bisa dibagikan apa adanya.
    const url = new URL(window.location.href);
    if (kunci) url.searchParams.set('q', search.value.trim()); else url.searchParams.delete('q');
    if (status) url.searchParams.set('status', status); else url.searchParams.delete('status');
    if (typeof sort !== 'undefined' && sort !== 'nim') url.searchParams.set('sort', sort);
    else url.searchParams.delete('sort');
    if (typeof dir !== 'undefined' && dir === 'desc') url.searchParams.set('dir', dir);
    else url.searchParams.delete('dir');
    window.history.replaceState(null, '', url);
  }

  if (search) {
    let tunda;
    search.addEventListener('input', function () {
      window.clearTimeout(tunda);
      tunda = window.setTimeout(terapkan, 120);
    });
    // Enter tidak perlu mengirim form: hasilnya sudah tampil saat mengetik.
    search.form.addEventListener('submit', function (event) {
      event.preventDefault();
      window.clearTimeout(tunda);
      terapkan();
    });
  }
  buttons.forEach(function (btn) {
    btn.addEventListener('click', function (event) {
      event.preventDefault();
      status = btn.dataset.status;
      terapkan();
    });
  });
  if (clear) clear.addEventListener('click', function (event) {
    event.preventDefault();
    if (search) search.value = '';
    status = '';
    terapkan();
    if (search) search.focus();
  });

  // --- Pengurutan ---------------------------------------------------------
  // Nilai diambil dari sel yang sudah tampil, bukan dari data terpisah, jadi
  // apa yang diurut selalu sama dengan apa yang dibaca pengguna.
  const heads = Array.from(table.querySelectorAll('th.sortable'));
  let sort = tools.dataset.sort || 'nim';
  let dir = tools.dataset.dir || 'asc';
  const barisKepala = table.tHead.rows[table.tHead.rows.length - 1];
  const awalKolomMk = barisKepala.cells.length
    - table.querySelectorAll('thead th.mk').length;

  function nilai(row, key) {
    if (key === 'nim') return row.dataset.search.split(' ')[0];
    if (key === 'nama') return row.children[2].textContent.trim().toLowerCase();
    if (key === 'status') return row.dataset.gap === '1' ? 1 : 0;
    const peta = { poin: 3, paket: 4, minimal: 5, nilai: 6 };
    let i = peta[key];
    if (i === undefined && key.indexOf('mk:') === 0) {
      // Kolom MK dimulai setelah kolom identitas. Jumlahnya dihitung dari
      // selisih lebar baris kepala dengan banyaknya kolom MK, sehingga tetap
      // benar untuk tata letak workbook (7 kolom) maupun CPMK (4 kolom).
      i = awalKolomMk + parseInt(key.slice(3), 10);
    }
    if (i === undefined) return null;
    const sel = row.children[i];
    if (!sel) return null;
    const teks = sel.textContent.trim().replace(',', '.');
    if (teks === '' || teks === '\u2013') return null;
    const angka = parseFloat(teks);
    return isNaN(angka) ? null : angka;
  }

  function urutkan() {
    const tbody = table.tBodies[0];
    const isi = [], kosongNilai = [];
    rows.forEach(function (row) {
      (nilai(row, sort) === null ? kosongNilai : isi).push(row);
    });
    const arah = dir === 'desc' ? -1 : 1;
    isi.sort(function (a, b) {
      const x = nilai(a, sort), y = nilai(b, sort);
      if (x < y) return -arah;
      if (x > y) return arah;
      // Seri dipecah dengan NIM supaya urutannya tidak berubah-ubah.
      return a.dataset.search < b.dataset.search ? -1 : 1;
    });
    // MK yang tidak diambil selalu di bawah, menaik maupun menurun.
    isi.concat(kosongNilai).forEach(function (row) { tbody.appendChild(row); });

    heads.forEach(function (th) {
      const tautan = th.querySelector('[data-sort]');
      const aktif = tautan && tautan.dataset.sort === sort;
      th.classList.toggle('is-sorted', !!aktif);
      th.classList.toggle('is-asc', !!aktif && dir === 'asc');
      if (aktif) th.setAttribute('aria-sort', dir === 'asc' ? 'ascending' : 'descending');
      else th.removeAttribute('aria-sort');
    });
    terapkan();
  }

  heads.forEach(function (th) {
    const tautan = th.querySelector('[data-sort]');
    if (!tautan) return;
    tautan.addEventListener('click', function (event) {
      event.preventDefault();
      const key = tautan.dataset.sort;
      dir = (key === sort && dir === 'asc') ? 'desc' : (key === sort ? 'asc' : 'asc');
      sort = key;
      urutkan();
    });
  });

  terapkan();
})();
