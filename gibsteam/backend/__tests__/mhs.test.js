const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('Mahasiswa API Endpoints', () => {
  const testMahasiswa = {
    nim: '24060123120035',
    nama: 'Budi Test',
  }

  const updatedTestMahasiswa = {
    nama: 'Budi Test Updated',
  }

  // Dependencies for CPL grades & peta nilai tests
  const testPl = {
    id_pl: 'PLMHS',
    deskripsi: 'PL for Mahasiswa CPL Test',
  }

  const testCpl = {
    id_cpl: 'CPLMHS',
    deskripsi: 'CPL for Mahasiswa Test',
    id_pl: testPl.id_pl,
  }

  const testCpmk = {
    id_cpmk: 'CPKMHS1',
    deskripsi: 'CPMK 1 for Mahasiswa Test',
    id_cpl: testCpl.id_cpl,
  }

  const testCpmk2 = {
    id_cpmk: 'CPKMHS2',
    deskripsi: 'CPMK 2 for Mahasiswa Test',
    id_cpl: testCpl.id_cpl,
  }

  const testKurikulum = {
    id_kurikulum: 'KURMHS',
    nama_kurikulum: 'Kurikulum Mahasiswa Test',
    tahun_mulai: 2024,
    jumlah_sks_minimal: 144,
  }

  const testMk = {
    kode_mk: 'MKMHS01',
    nama_mk: 'MK Mahasiswa Test',
    deskripsi: 'Deskripsi MK Mahasiswa Test',
  }

  const testPeriode = {
    id_periode: '20251',
  }

  const testMkPeriode = {
    id_kurikulum: testKurikulum.id_kurikulum,
    kode_mk: testMk.kode_mk,
    id_periode: testPeriode.id_periode,
    sks: 3,
    jenis_mk: 'Wajib',
  }

  const testNilaiMk = {
    nim: testMahasiswa.nim,
    nilai_akhir: 85,
  }

  let createdMkPeriodeId

  const deleteDataInDB = async () => {
    try {
      // Delete in reverse dependency order
      await pool.query('DELETE FROM nilai_cpmk WHERE nim = $1', [testMahasiswa.nim])
      await pool.query('DELETE FROM nilai_mk WHERE nim = $1', [testMahasiswa.nim])

      const mkPeriodeResult = await pool.query(
        'SELECT id_mk_periode FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode],
      )

      if (mkPeriodeResult.rows.length > 0) {
        const mkPeriodeId = mkPeriodeResult.rows[0].id_mk_periode

        await pool.query('DELETE FROM bobot_cpmk WHERE id_mk_periode = $1', [mkPeriodeId])
      }

      await pool.query('DELETE FROM cpmk_mk WHERE id_mk = $1', [testMk.kode_mk])
      await pool.query(
        'DELETE FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode],
      )
      await pool.query('DELETE FROM mahasiswa WHERE nim = $1', [testMahasiswa.nim])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk IN ($1, $2)',
        [testCpmk.id_cpmk, testCpmk2.id_cpmk])
      await pool.query('DELETE FROM cpl WHERE id_cpl = $1', [testCpl.id_cpl])
      await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])
      await pool.query('DELETE FROM kurikulum WHERE id_kurikulum = $1', [testKurikulum.id_kurikulum])
      await pool.query('DELETE FROM mk WHERE kode_mk = $1', [testMk.kode_mk])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', [testPeriode.id_periode])
    } catch (error) {
      console.log('Cleanup error (ignored):', error.message)
    }
  }

  beforeAll(async () => {
    await deleteDataInDB()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  // ===========================================
  // CRUD Tests
  // ===========================================

  describe('POST /api/add/mahasiswa', () => {
    it('should create a new mahasiswa successfully', async () => {
      const response = await request(app)
        .post('/api/add/mahasiswa')
        .send(testMahasiswa)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nim).toBe(testMahasiswa.nim)
      expect(response.body.data.nama).toBe(testMahasiswa.nama)
    })

    it('should fail if NIM already exists', async () => {
      const response = await request(app)
        .post('/api/add/mahasiswa')
        .send(testMahasiswa)

      expect(response.statusCode).toBe(409)
      expect(response.body.message).toBe('Mahasiswa with this NIM already exists.')
    })

    it('should fail with missing nim', async () => {
      const response = await request(app)
        .post('/api/add/mahasiswa')
        .send({ nama: 'Mahasiswa Tanpa NIM' })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing nama', async () => {
      const response = await request(app)
        .post('/api/add/mahasiswa')
        .send({ nim: testMahasiswa.nim })

      expect(response.statusCode).toBe(400)
    })
  })

  describe('GET /api/list/mahasiswa', () => {
    it('should get all mahasiswa', async () => {
      const response = await request(app).get('/api/list/mahasiswa')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
    })
  })

  describe('GET /api/view/mahasiswa/:nim', () => {
    it('should get a mahasiswa by NIM', async () => {
      const response = await request(app).get(`/api/view/mahasiswa/${testMahasiswa.nim}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nim).toBe(testMahasiswa.nim)
    })

    it('should return 404 if mahasiswa not found', async () => {
      const response = await request(app).get('/api/view/mahasiswa/NIM_TIDAK_ADA')

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('Mahasiswa not found.')
    })
  })

  describe('PUT /api/update/mahasiswa/:nim', () => {
    it('should update a mahasiswa successfully', async () => {
      const response = await request(app)
        .put(`/api/update/mahasiswa/${testMahasiswa.nim}`)
        .send({ nim: testMahasiswa.nim, ...updatedTestMahasiswa })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nama).toBe(updatedTestMahasiswa.nama)
    })

    it('should return 404 if mahasiswa to update is not found', async () => {
      const response = await request(app)
        .put('/api/update/mahasiswa/NIM_TIDAK_ADA')
        .send(updatedTestMahasiswa)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with missing validation data', async () => {
      const response = await request(app)
        .put(`/api/update/mahasiswa/${testMahasiswa.nim}`)
        .send({})

      expect(response.statusCode).toBe(400)
    })
  })

  // ===========================================
  // CPL Grades & Peta Nilai Tests
  // ===========================================

  describe('CPL Grades Endpoints', () => {
    beforeAll(async () => {
      // Setup full dependency chain for CPL grades queries
      await request(app).post('/api/add/pl').send(testPl)
      await request(app).post('/api/add/cpl').send(testCpl)
      await request(app).post('/api/add/cpmk').send(testCpmk)
      await request(app).post('/api/add/cpmk').send(testCpmk2)
      await request(app).post('/api/add/kurikulum').send(testKurikulum)
      await request(app).post('/api/add/mata-kuliah').send(testMk)
      await request(app).post('/api/add/periode').send(testPeriode)

      // Create MK Periode
      const mkPeriodeRes = await request(app).post('/api/add/mk-periode').send(testMkPeriode)

      createdMkPeriodeId = mkPeriodeRes.body.data.id_mk_periode

      // Create CPMK-MK associations
      await request(app).post('/api/add/cpmk-mk').send({
        id_cpmk: testCpmk.id_cpmk,
        id_mk: testMk.kode_mk,
      })
      await request(app).post('/api/add/cpmk-mk').send({
        id_cpmk: testCpmk2.id_cpmk,
        id_mk: testMk.kode_mk,
      })

      // Create Nilai MK for the test mahasiswa
      await request(app).post('/api/add/nilai-mk').send({
        ...testNilaiMk,
        id_mk_periode: createdMkPeriodeId,
      })
    })

    // -------------------------------------------
    // GET /api/view/mahasiswa/cpl-per-grades/:nim/:periode
    // -------------------------------------------
    describe('GET /api/view/mahasiswa/cpl-per-grades/:nim/:periode', () => {
      it('should get CPL grades for a mahasiswa in a specific periode', async () => {
        const response = await request(app)
          .get(`/api/view/mahasiswa/cpl-per-grades/${testMahasiswa.nim}/${testPeriode.id_periode}`)

        expect(response.statusCode).toBe(200)
        expect(response.body.success).toBe(true)
        expect(Array.isArray(response.body.data)).toBe(true)
        expect(response.body.data.length).toBeGreaterThanOrEqual(1)

        const firstRow = response.body.data[0]

        expect(firstRow.nim).toBe(testMahasiswa.nim)
        expect(firstRow.id_periode).toBe(testPeriode.id_periode)
        expect(firstRow.id_cpl).toBe(testCpl.id_cpl)
        expect(firstRow.nama_mk).toBe(testMk.nama_mk)
        expect(firstRow.nilai_akhir).toBeDefined()
      })

      it('should return empty array for non-existent NIM', async () => {
        const response = await request(app)
          .get(`/api/view/mahasiswa/cpl-per-grades/99999999999999/${testPeriode.id_periode}`)

        expect(response.statusCode).toBe(200)
        expect(response.body.success).toBe(true)
        expect(Array.isArray(response.body.data)).toBe(true)
        expect(response.body.data.length).toBe(0)
      })

      it('should return empty array for non-existent periode', async () => {
        const response = await request(app)
          .get(`/api/view/mahasiswa/cpl-per-grades/${testMahasiswa.nim}/99999`)

        expect(response.statusCode).toBe(200)
        expect(response.body.success).toBe(true)
        expect(Array.isArray(response.body.data)).toBe(true)
        expect(response.body.data.length).toBe(0)
      })
    })

    // -------------------------------------------
    // GET /api/view/mahasiswa/cpl-per-grades/:nim
    // -------------------------------------------
    describe('GET /api/view/mahasiswa/cpl-per-grades/:nim', () => {
      it('should get all CPL grades for a mahasiswa across all periodes', async () => {
        const response = await request(app)
          .get(`/api/view/mahasiswa/cpl-per-grades/${testMahasiswa.nim}`)

        expect(response.statusCode).toBe(200)
        expect(response.body.success).toBe(true)
        expect(Array.isArray(response.body.data)).toBe(true)
        expect(response.body.data.length).toBeGreaterThanOrEqual(1)

        const firstRow = response.body.data[0]

        expect(firstRow.nim).toBe(testMahasiswa.nim)
        expect(firstRow.id_cpl).toBe(testCpl.id_cpl)
        expect(firstRow.nama_mk).toBe(testMk.nama_mk)
        expect(firstRow.id_periode).toBeDefined()
        expect(firstRow.nilai_akhir).toBeDefined()
      })

      it('should return empty array for non-existent NIM', async () => {
        const response = await request(app)
          .get('/api/view/mahasiswa/cpl-per-grades/99999999999999')

        expect(response.statusCode).toBe(200)
        expect(response.body.success).toBe(true)
        expect(Array.isArray(response.body.data)).toBe(true)
        expect(response.body.data.length).toBe(0)
      })
    })

    // -------------------------------------------
    // GET /api/view/mahasiswa/peta-nilai/:nim
    // -------------------------------------------
    describe('GET /api/view/mahasiswa/peta-nilai/:nim', () => {
      it('should get peta nilai for a mahasiswa', async () => {
        const response = await request(app)
          .get(`/api/view/mahasiswa/peta-nilai/${testMahasiswa.nim}`)

        expect(response.statusCode).toBe(200)
        expect(response.body.success).toBe(true)
        expect(Array.isArray(response.body.data)).toBe(true)
      })

      it('should return data for non-existent NIM without error', async () => {
        const response = await request(app)
          .get('/api/view/mahasiswa/peta-nilai/99999999999999')

        expect(response.statusCode).toBe(200)
        expect(response.body.success).toBe(true)
        expect(Array.isArray(response.body.data)).toBe(true)
      })
    })
  })

  // ===========================================
  // DELETE Tests (run last)
  // ===========================================

  describe('DELETE /api/delete/mahasiswa/:nim', () => {
    beforeAll(async () => {
      // Clean up CPL grades dependencies before deleting mahasiswa
      await pool.query('DELETE FROM nilai_cpmk WHERE nim = $1', [testMahasiswa.nim])
      await pool.query('DELETE FROM nilai_mk WHERE nim = $1', [testMahasiswa.nim])
    })

    it('should delete a mahasiswa successfully', async () => {
      const response = await request(app).delete(`/api/delete/mahasiswa/${testMahasiswa.nim}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toBe('Mahasiswa deleted successfully.')
    })

    it('should return 404 if mahasiswa to delete is not found', async () => {
      const response = await request(app).delete(`/api/delete/mahasiswa/${testMahasiswa.nim}`)

      expect(response.statusCode).toBe(404)
    })
  })
})
