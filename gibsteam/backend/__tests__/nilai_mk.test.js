const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('Nilai MK API Endpoints with Auto-Generate CPMK', () => {
  // Test data

  const testPl = {
    id_pl: 'PLK',
    deskripsi: 'PL for Nilai MK Test',
  }

  const testCpl = {
    id_cpl: 'CPLK',

    deskripsi: 'CPL for Nilai MK Test',
    id_pl: testPl.id_pl,
  }

  const testCpmk1 = {
    id_cpmk: 'CPM1',
    deskripsi: 'CPMK 1 for Nilai MK Test',

    id_cpl: testCpl.id_cpl,
  }

  const testCpmk2 = {
    id_cpmk: 'CPM2',
    deskripsi: 'CPMK 2 for Nilai MK Test',
    id_cpl: testCpl.id_cpl,
  }

  const testCpmk3 = {
    id_cpmk: 'CPM3',
    deskripsi: 'CPMK 3 for Nilai MK Test',
    id_cpl: testCpl.id_cpl,
  }

  const testCpmk4 = {

    id_cpmk: 'CPM4',
    deskripsi: 'CPMK 4 for Nilai MK Test',
    id_cpl: testCpl.id_cpl,
  }

  const testKurikulum = {
    id_kurikulum: 'KURK',
    nama_kurikulum: 'Kurikulum Nilai MK Test',
    tahun_mulai: 2024,
    jumlah_sks_minimal: 144,
  }

  const testMk = {
    kode_mk: 'MK01',
    nama_mk: 'MK Nilai',
    deskripsi: 'Deskripsi MK Nilai MK Test',
  }

  const testPeriode = {
    id_periode: '20241',
  }

  const testMahasiswa = {
    nim: '24060123140001', // Must be exactly 14 digits and numeric
    nama: 'Mahasiswa Test Nilai MK',
  }

  const testMkPeriode = {
    id_kurikulum: 'KURK',
    kode_mk: 'MK01',

    id_periode: '20241',
    sks: 3,
    jenis_mk: 'Wajib',

  }

  const testNilaiMk = {
    nim: '24060123140001', // Must match testMahasiswa.nim
    nilai_akhir: 85, // Number, not string
  }

  const updatedNilaiMk = {
    nilai_akhir: 90, // Number, not string
  }

  let createdMkPeriodeId

  /**
   * Delete all test data in reverse dependency order

   */
  const deleteDataInDB = async () => {
    try {
      // Delete nilai_cpmk first (depends on nilai_mk)
      await pool.query('DELETE FROM nilai_cpmk WHERE nim = $1', [testMahasiswa.nim])

      // Delete nilai_mk

      await pool.query('DELETE FROM nilai_mk WHERE nim = $1', [testMahasiswa.nim])

      // Get mk_periode id before deleting
      const mkPeriodeResult = await pool.query(

        'SELECT id_mk_periode FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode],
      )

      if (mkPeriodeResult.rows.length > 0) {
        const mkPeriodeId = mkPeriodeResult.rows[0].id_mk_periode

        await pool.query('DELETE FROM bobot_cpmk WHERE id_mk_periode = $1', [mkPeriodeId])
      }

      // Delete cpmk_mk associations
      await pool.query('DELETE FROM cpmk_mk WHERE id_mk = $1', [testMk.kode_mk])

      // Delete mk_periode
      await pool.query(
        'DELETE FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode],
      )

      // Delete mahasiswa
      await pool.query('DELETE FROM mahasiswa WHERE nim = $1', [testMahasiswa.nim])

      // Delete cpmk (has FK to cpl)
      await pool.query('DELETE FROM cpmk WHERE id_cpmk IN ($1, $2, $3, $4)',
        [testCpmk1.id_cpmk, testCpmk2.id_cpmk, testCpmk3.id_cpmk, testCpmk4.id_cpmk])

      // Delete cpl (has FK to pl)
      await pool.query('DELETE FROM cpl WHERE id_cpl = $1', [testCpl.id_cpl])

      // Delete pl
      await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])

      // Delete other test entities
      await pool.query('DELETE FROM kurikulum WHERE id_kurikulum = $1', [testKurikulum.id_kurikulum])
      await pool.query('DELETE FROM mk WHERE kode_mk = $1', [testMk.kode_mk])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', [testPeriode.id_periode])
    } catch (error) {
      console.log('Cleanup error (ignored):', error.message)
    }
  }

  /**
   * Setup test data

   */
  beforeAll(async () => {
    await deleteDataInDB()

    // Create dependencies
    await request(app).post('/api/add/pl').send(testPl)

    await request(app).post('/api/add/cpl').send(testCpl)
    await request(app).post('/api/add/cpmk').send(testCpmk1)
    await request(app).post('/api/add/cpmk').send(testCpmk2)
    await request(app).post('/api/add/cpmk').send(testCpmk3)
    await request(app).post('/api/add/cpmk').send(testCpmk4)
    await request(app).post('/api/add/kurikulum').send(testKurikulum)
    await request(app).post('/api/add/mata-kuliah').send(testMk)
    await request(app).post('/api/add/periode').send(testPeriode)
    await request(app).post('/api/add/mahasiswa').send(testMahasiswa)

    // Create MK Periode

    const mkPeriodeRes = await request(app).post('/api/add/mk-periode').send(testMkPeriode)

    createdMkPeriodeId = mkPeriodeRes.body.data.id_mk_periode

    console.log('Setup Complete:')
    console.log('- MK Periode ID:', createdMkPeriodeId)
    console.log('- MK Periode Response:', mkPeriodeRes.statusCode)

    // Create CPMK-MK associations (mapping)
    const cpmk1Res = await request(app).post('/api/add/cpmk-mk').send({
      id_cpmk: testCpmk1.id_cpmk,
      id_mk: testMk.kode_mk,
    })
    const cpmk2Res = await request(app).post('/api/add/cpmk-mk').send({
      id_cpmk: testCpmk2.id_cpmk,
      id_mk: testMk.kode_mk,
    })
    const cpmk3Res = await request(app).post('/api/add/cpmk-mk').send({
      id_cpmk: testCpmk3.id_cpmk,
      id_mk: testMk.kode_mk,

    })
    const cpmk4Res = await request(app).post('/api/add/cpmk-mk').send({
      id_cpmk: testCpmk4.id_cpmk,
      id_mk: testMk.kode_mk,
    })

    console.log('- CPMK Mappings:', [
      cpmk1Res.statusCode,
      cpmk2Res.statusCode,
      cpmk3Res.statusCode,
      cpmk4Res.statusCode,

    ])
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  // ===========================================
  // POST /api/add/nilai-mk (Auto-Generate CPMK)
  // ===========================================
  describe('POST /api/add/nilai-mk', () => {
    it('should create nilai_mk and auto-generate nilai_cpmk successfully', async () => {
      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({
          ...testNilaiMk,
          id_mk_periode: createdMkPeriodeId,
        })

      // Debug: print response if failed
      if (response.statusCode !== 201) {
        console.log('Response Body:', JSON.stringify(response.body, null, 2))
      }

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nilai_mk).toBeDefined()
      expect(response.body.data.nilai_mk.nim).toBe(testNilaiMk.nim)
      expect(response.body.data.nilai_mk.nilai_akhir).toBe(testNilaiMk.nilai_akhir)

      // Check auto-generated CPMK info
      const d = response.body.data.auto_generated_cpmk

      expect(d).toBeDefined()
      expect(d.mode).toBe('equal')
      expect(d.total_cpmk).toBe(4)
      expect(d.distribusi).toHaveLength(4)
      d.distribusi.forEach(item => expect(item.nilai).toBe(21.25)) // 85/4
      expect(d.distribusi.reduce((s, x) => s + x.nilai, 0)).toBeCloseTo(85, 2)
    })

    it('should verify nilai_cpmk records were created in database', async () => {
      const result = await pool.query(
        'SELECT * FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2 ORDER BY id_cpmk ASC',
        [testNilaiMk.nim, createdMkPeriodeId],
      )

      expect(result.rows).toHaveLength(4)

      // Verify each CPMK has correct nilai
      result.rows.forEach(row => {
        expect(parseFloat(row.nilai)).toBe(21.25)
      })

      // Verify sum equals nilai_akhir
      const sum = result.rows.reduce((acc, row) => acc + parseFloat(row.nilai), 0)

      expect(sum).toBeCloseTo(85, 1)

    })

    it('should fail if nilai_akhir <= 0', async () => {
      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({

          nim: '24060123140003', // 14 digits
          id_mk_periode: createdMkPeriodeId,
          nilai_akhir: 0,
        })

      expect(response.statusCode).toBe(400)
      expect(response.body.message).toContain('greater than 0')
    })

    it('should fail if mahasiswa not found', async () => {
      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({
          nim: '99999999999999',

          id_mk_periode: createdMkPeriodeId,
          nilai_akhir: 85,
        })

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toContain('Mahasiswa')
    })

    it('should fail if mk_periode not found', async () => {
      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({

          nim: testNilaiMk.nim,
          id_mk_periode: 999999,
          nilai_akhir: 85,
        })

      expect(response.statusCode).toBe(404)

      expect(response.body.message).toContain('MK Periode')
    })

    it('should fail if nilai_mk already exists', async () => {
      const response = await request(app)
        .post('/api/add/nilai-mk')

        .send({
          ...testNilaiMk,
          id_mk_periode: createdMkPeriodeId,
        })

      expect(response.statusCode).toBe(409)
      expect(response.body.message).toContain('already exists')
    })

    it('should fail if MK has no CPMK mapping', async () => {
      // Create MK without CPMK mapping
      const mkWithoutCpmk = {
        kode_mk: 'MKNMK002',
        nama_mk: 'MK Without CPMK',
        deskripsi: 'Test MK',
      }
      const periodeTest = { id_periode: '20242' }
      const mkPeriodeWithoutCpmk = {
        id_kurikulum: testKurikulum.id_kurikulum,
        kode_mk: mkWithoutCpmk.kode_mk,

        id_periode: periodeTest.id_periode,
        sks: 3,
        jenis_mk: 'Wajib',
      }

      await request(app).post('/api/add/mata-kuliah').send(mkWithoutCpmk)
      await request(app).post('/api/add/periode').send(periodeTest)
      const mkPeriodeRes = await request(app).post('/api/add/mk-periode').send(mkPeriodeWithoutCpmk)

      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({
          nim: testNilaiMk.nim,
          id_mk_periode: mkPeriodeRes.body.data.id_mk_periode,
          nilai_akhir: 85,
        })

      expect(response.statusCode).toBe(400)
      expect(response.body.message).toContain('no associated CPMKs')

      // Cleanup
      await pool.query('DELETE FROM mk_periode WHERE kode_mk = $1', [mkWithoutCpmk.kode_mk])
      await pool.query('DELETE FROM mk WHERE kode_mk = $1', [mkWithoutCpmk.kode_mk])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', [periodeTest.id_periode])
    })

    it('should handle decimal nilai correctly', async () => {
      const mhs2 = { nim: '24060123140002', nama: 'Mahasiswa Test 2' } // 14 digits

      await request(app).post('/api/add/mahasiswa').send(mhs2)

      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({

          nim: mhs2.nim,
          id_mk_periode: createdMkPeriodeId,
          nilai_akhir: 87.5,
        })

      expect(response.statusCode).toBe(201)

      // 87.5/4 = 21.875 → largest-remainder: [21.88, 21.88, 21.87, 21.87], Σ = 87.5 (bukan 87.52)
      const d = response.body.data.auto_generated_cpmk

      expect(d.distribusi).toHaveLength(4)
      const nilaiSorted = d.distribusi.map(x => x.nilai).sort((a, b) => b - a)

      expect(nilaiSorted).toEqual([21.88, 21.88, 21.87, 21.87])
      expect(d.distribusi.reduce((s, x) => s + x.nilai, 0)).toBeCloseTo(87.5, 2)

      // Cleanup
      await pool.query('DELETE FROM nilai_cpmk WHERE nim = $1', [mhs2.nim])
      await pool.query('DELETE FROM nilai_mk WHERE nim = $1', [mhs2.nim])
      await pool.query('DELETE FROM mahasiswa WHERE nim = $1', [mhs2.nim])
    })
  })

  // ===========================================
  // GET /api/list/nilai-mk
  // ===========================================
  describe('GET /api/list/nilai-mk', () => {
    it('should get all nilai_mk', async () => {
      const response = await request(app).get('/api/list/nilai-mk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)

      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })

    it('should filter by nim', async () => {
      const response = await request(app)
        .get('/api/list/nilai-mk')
        .query({ nim: testNilaiMk.nim })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].nim).toBe(testNilaiMk.nim)
    })

    it('should filter by id_mk_periode', async () => {
      const response = await request(app)
        .get('/api/list/nilai-mk')

        .query({ id_mk_periode: createdMkPeriodeId })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_mk_periode).toBe(createdMkPeriodeId)
    })
  })

  // ===========================================
  // GET /api/view/nilai-mk/:nim/:id_mk_periode
  // ===========================================
  describe('GET /api/view/nilai-mk/:nim/:id_mk_periode', () => {

    it('should get nilai_mk by id', async () => {
      const response = await request(app)

        .get(`/api/view/nilai-mk/${testNilaiMk.nim}/${createdMkPeriodeId}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)

      expect(response.body.data.nim).toBe(testNilaiMk.nim)
      expect(response.body.data.id_mk_periode).toBe(createdMkPeriodeId)

    })

    it('should fail if nilai_mk not found', async () => {

      const response = await request(app)
        .get('/api/view/nilai-mk/99999999999999/999999')

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toContain('not found')
    })
  })

  // ===========================================
  // PUT /api/update/nilai-mk/:nim/:id_mk_periode (Recalculate CPMK)
  // ===========================================
  describe('PUT /api/update/nilai-mk/:nim/:id_mk_periode', () => {
    it('should update nilai_mk and recalculate nilai_cpmk', async () => {
      const response = await request(app)

        .put(`/api/update/nilai-mk/${testNilaiMk.nim}/${createdMkPeriodeId}`)
        .send(updatedNilaiMk)

      expect(response.statusCode).toBe(200)

      expect(response.body.success).toBe(true)
      expect(response.body.data.nilai_mk.nilai_akhir).toBe(updatedNilaiMk.nilai_akhir)

      // Check recalculated CPMK info
      const d = response.body.data.recalculated_cpmk

      expect(d).toBeDefined()
      expect(d.mode).toBe('equal')
      expect(d.total_cpmk).toBe(4)
      d.distribusi.forEach(item => expect(item.nilai).toBe(22.5)) // 90/4
      expect(d.distribusi.reduce((s, x) => s + x.nilai, 0)).toBeCloseTo(90, 2)
    })

    it('should verify nilai_cpmk were recalculated in database', async () => {
      const result = await pool.query(

        'SELECT * FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2',
        [testNilaiMk.nim, createdMkPeriodeId],
      )

      expect(result.rows).toHaveLength(4)

      // Verify each CPMK has updated nilai
      result.rows.forEach(row => {
        expect(parseFloat(row.nilai)).toBe(22.5)
      })

      // Verify sum equals updated nilai_akhir
      const sum = result.rows.reduce((acc, row) => acc + parseFloat(row.nilai), 0)

      expect(sum).toBe(90)

    })

    it('should fail if nilai_akhir <= 0', async () => {
      const response = await request(app)
        .put(`/api/update/nilai-mk/${testNilaiMk.nim}/${createdMkPeriodeId}`)
        .send({ nilai_akhir: -5 })

      expect(response.statusCode).toBe(400)
      expect(response.body.errors[0].message).toContain('between 0 and 100')
    })

    it('should fail if nilai_mk not found', async () => {
      const response = await request(app)
        .put('/api/update/nilai-mk/99999999999999/999999')

        .send(updatedNilaiMk)

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toContain('not found')
    })

    it('should handle update with decimal values', async () => {
      const response = await request(app)
        .put(`/api/update/nilai-mk/${testNilaiMk.nim}/${createdMkPeriodeId}`)
        .send({ nilai_akhir: 88.8 })

      expect(response.statusCode).toBe(200)
      const d = response.body.data.recalculated_cpmk

      d.distribusi.forEach(item => expect(item.nilai).toBe(22.2)) // 88.8/4
      expect(d.distribusi.reduce((s, x) => s + x.nilai, 0)).toBeCloseTo(88.8, 2)
    })
  })

  // ===========================================
  // DELETE /api/delete/nilai-mk/:nim/:id_mk_periode (Cascade Delete)
  // ===========================================
  describe('DELETE /api/delete/nilai-mk/:nim/:id_mk_periode', () => {
    it('should delete nilai_mk and cascade delete nilai_cpmk', async () => {
      // First verify nilai_cpmk exist
      const beforeDelete = await pool.query(
        'SELECT * FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2',
        [testNilaiMk.nim, createdMkPeriodeId],
      )

      expect(beforeDelete.rows.length).toBe(4)

      // Delete nilai_mk
      const response = await request(app)
        .delete(`/api/delete/nilai-mk/${testNilaiMk.nim}/${createdMkPeriodeId}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toContain('deleted successfully')

      // Verify nilai_cpmk were also deleted (cascade)
      const afterDelete = await pool.query(
        'SELECT * FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2',
        [testNilaiMk.nim, createdMkPeriodeId],

      )

      expect(afterDelete.rows.length).toBe(0)
    })

    it('should fail if nilai_mk not found', async () => {
      const response = await request(app)
        .delete(`/api/delete/nilai-mk/${testNilaiMk.nim}/${createdMkPeriodeId}`)

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toContain('not found')
    })
  })

  // ===========================================
  // Edge Cases & Integration Tests

  // ===========================================
  describe('Edge Cases & Integration', () => {
    it('should handle overwrite when nilai_cpmk already exists', async () => {
      // Create nilai_mk first (this creates nilai_cpmk)
      await request(app)
        .post('/api/add/nilai-mk')

        .send({
          ...testNilaiMk,
          id_mk_periode: createdMkPeriodeId,
        })

      // Manually modify one nilai_cpmk
      await pool.query(

        'UPDATE nilai_cpmk SET nilai = 50 WHERE nim = $1 AND id_mk_periode = $2 AND id_cpmk = $3',

        [testNilaiMk.nim, createdMkPeriodeId, testCpmk1.id_cpmk],
      )

      // Update nilai_mk (should overwrite all nilai_cpmk)
      const response = await request(app)
        .put(`/api/update/nilai-mk/${testNilaiMk.nim}/${createdMkPeriodeId}`)
        .send({ nilai_akhir: 80 })

      expect(response.statusCode).toBe(200)

      // Verify all nilai_cpmk were overwritten to the same value
      const result = await pool.query(
        'SELECT * FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2',
        [testNilaiMk.nim, createdMkPeriodeId],
      )

      result.rows.forEach(row => {
        expect(parseFloat(row.nilai)).toBe(20) // 80/4
      })

      // Cleanup
      await pool.query('DELETE FROM nilai_cpmk WHERE nim = $1', [testNilaiMk.nim])
      await pool.query('DELETE FROM nilai_mk WHERE nim = $1', [testNilaiMk.nim])
    })

    it('should handle MK with single CPMK', async () => {

      // Create new MK with only 1 CPMK
      const singleCpmk = {

        id_cpmk: 'CPMKSNGL',
        deskripsi: 'Single CPMK',

        id_cpl: testCpl.id_cpl,
      }
      const singleMk = {
        kode_mk: 'MKSINGLE',
        nama_mk: 'MK Single CPMK',
        deskripsi: 'Test',
      }
      const singlePeriode = { id_periode: '29999' }
      const singleMkPeriode = {
        id_kurikulum: testKurikulum.id_kurikulum,
        kode_mk: singleMk.kode_mk,

        id_periode: singlePeriode.id_periode,
        sks: 2,
        jenis_mk: 'Wajib',
      }

      // Pre-cleanup in case previous run left stale data (FK order: nilai_cpmk → nilai_mk → mk_periode)
      await pool.query(
        'DELETE FROM nilai_cpmk WHERE id_mk_periode IN (SELECT id_mk_periode FROM mk_periode WHERE kode_mk = $1)',
        [singleMk.kode_mk],
      )
      await pool.query(
        'DELETE FROM nilai_mk WHERE id_mk_periode IN (SELECT id_mk_periode FROM mk_periode WHERE kode_mk = $1)',
        [singleMk.kode_mk],
      )
      await pool.query('DELETE FROM cpmk_mk WHERE id_cpmk = $1', [singleCpmk.id_cpmk])
      await pool.query('DELETE FROM mk_periode WHERE kode_mk = $1', [singleMk.kode_mk])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [singleCpmk.id_cpmk])
      await pool.query('DELETE FROM mk WHERE kode_mk = $1', [singleMk.kode_mk])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', [singlePeriode.id_periode])

      await request(app).post('/api/add/cpmk').send(singleCpmk)
      await request(app).post('/api/add/mata-kuliah').send(singleMk)
      await request(app).post('/api/add/periode').send(singlePeriode)
      const mkRes = await request(app).post('/api/add/mk-periode').send(singleMkPeriode)

      await request(app).post('/api/add/cpmk-mk').send({
        id_cpmk: singleCpmk.id_cpmk,
        id_mk: singleMk.kode_mk,
      })

      const response = await request(app)

        .post('/api/add/nilai-mk')
        .send({
          nim: testNilaiMk.nim,

          id_mk_periode: mkRes.body.data.id_mk_periode,

          nilai_akhir: 85,
        })

      expect(response.statusCode).toBe(201)
      const d = response.body.data.auto_generated_cpmk

      expect(d.total_cpmk).toBe(1)
      expect(d.distribusi).toHaveLength(1)
      expect(d.distribusi[0].nilai).toBe(85) // 85/1

      // Cleanup
      await pool.query('DELETE FROM nilai_cpmk WHERE id_cpmk = $1', [singleCpmk.id_cpmk])

      await pool.query('DELETE FROM nilai_mk WHERE id_mk_periode = $1', [mkRes.body.data.id_mk_periode])
      await pool.query('DELETE FROM cpmk_mk WHERE id_cpmk = $1', [singleCpmk.id_cpmk])
      await pool.query('DELETE FROM mk_periode WHERE kode_mk = $1', [singleMk.kode_mk])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [singleCpmk.id_cpmk])
      await pool.query('DELETE FROM mk WHERE kode_mk = $1', [singleMk.kode_mk])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', [singlePeriode.id_periode])
    })

    it('should rollback transaction on error', async () => {
      // Try to create with invalid data that will fail during transaction
      const mhs3 = { nim: '24060123140003', nama: 'Test 3' } // 14 digits

      await request(app).post('/api/add/mahasiswa').send(mhs3)

      // Temporarily break cpmk_mk data
      await pool.query('DELETE FROM cpmk_mk WHERE id_mk = $1', [testMk.kode_mk])

      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({
          nim: mhs3.nim,
          id_mk_periode: createdMkPeriodeId,
          nilai_akhir: 85,
        })

      expect(response.statusCode).toBe(400)

      // Verify nilai_mk was NOT created (rollback worked)
      const checkNilaiMk = await pool.query(
        'SELECT * FROM nilai_mk WHERE nim = $1',
        [mhs3.nim],
      )

      expect(checkNilaiMk.rows.length).toBe(0)

      // Restore cpmk_mk data
      await request(app).post('/api/add/cpmk-mk').send({

        id_cpmk: testCpmk1.id_cpmk,
        id_mk: testMk.kode_mk,
      })
      await request(app).post('/api/add/cpmk-mk').send({
        id_cpmk: testCpmk2.id_cpmk,
        id_mk: testMk.kode_mk,
      })
      await request(app).post('/api/add/cpmk-mk').send({
        id_cpmk: testCpmk3.id_cpmk,
        id_mk: testMk.kode_mk,
      })
      await request(app).post('/api/add/cpmk-mk').send({
        id_cpmk: testCpmk4.id_cpmk,
        id_mk: testMk.kode_mk,
      })

      // Cleanup
      await pool.query('DELETE FROM mahasiswa WHERE nim = $1', [mhs3.nim])
    })
  })

  // ===========================================
  // POST/PUT nilai-mk with bobot_cpmk (Weighted distribution)
  // ===========================================
  describe('POST /api/add/nilai-mk — Weighted (bobot_cpmk)', () => {
    const wMk = { kode_mk: 'MKWGT', nama_mk: 'MK Weighted', deskripsi: 'Test Weighted' }
    const wPeriode = { id_periode: '20251' }
    const wMkPeriode = {
      id_kurikulum: testKurikulum.id_kurikulum,
      kode_mk: 'MKWGT',
      id_periode: '20251',
      sks: 3,
      jenis_mk: 'Wajib',
    }

    let wMkPeriodeId

    const cleanupW = async () => {
      await pool.query(
        'DELETE FROM nilai_cpmk WHERE id_mk_periode IN (SELECT id_mk_periode FROM mk_periode WHERE kode_mk = $1)',
        [wMk.kode_mk],
      )
      await pool.query(
        'DELETE FROM nilai_mk WHERE id_mk_periode IN (SELECT id_mk_periode FROM mk_periode WHERE kode_mk = $1)',
        [wMk.kode_mk],
      )
      await pool.query(
        'DELETE FROM bobot_cpmk WHERE id_mk_periode IN (SELECT id_mk_periode FROM mk_periode WHERE kode_mk = $1)',
        [wMk.kode_mk],
      )
      await pool.query('DELETE FROM cpmk_mk WHERE id_mk = $1', [wMk.kode_mk])
      await pool.query('DELETE FROM mk_periode WHERE kode_mk = $1', [wMk.kode_mk])
      await pool.query('DELETE FROM mk WHERE kode_mk = $1', [wMk.kode_mk])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', [wPeriode.id_periode])
    }

    const seedBobot = async (bobotByCpmk) => {
      for (const [id_cpmk, bobot_persen] of Object.entries(bobotByCpmk)) {
        await request(app).post('/api/add/bobot-cpmk').send({
          id_mk_periode: wMkPeriodeId,
          id_cpmk,
          bobot_persen,
        })
      }
    }

    const byId = (distribusi) => Object.fromEntries(distribusi.map(x => [x.id_cpmk, x.nilai]))

    beforeAll(async () => {
      await cleanupW()

      await request(app).post('/api/add/mata-kuliah').send(wMk)
      await request(app).post('/api/add/periode').send(wPeriode)
      const res = await request(app).post('/api/add/mk-periode').send(wMkPeriode)

      wMkPeriodeId = res.body.data.id_mk_periode

      for (const c of [testCpmk1, testCpmk2, testCpmk3, testCpmk4]) {
        await request(app).post('/api/add/cpmk-mk').send({ id_cpmk: c.id_cpmk, id_mk: wMk.kode_mk })
      }
    })

    afterEach(async () => {
      await pool.query('DELETE FROM nilai_cpmk WHERE id_mk_periode = $1', [wMkPeriodeId])
      await pool.query('DELETE FROM nilai_mk WHERE id_mk_periode = $1', [wMkPeriodeId])
      await pool.query('DELETE FROM bobot_cpmk WHERE id_mk_periode = $1', [wMkPeriodeId])
    })

    afterAll(cleanupW)

    it('should distribute by weight when total bobot = 100% (Σ = nilai_akhir)', async () => {
      await seedBobot({ CPM1: 40, CPM2: 30, CPM3: 20, CPM4: 10 })

      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({ nim: testMahasiswa.nim, id_mk_periode: wMkPeriodeId, nilai_akhir: 85 })

      expect(response.statusCode).toBe(201)

      const d = response.body.data.auto_generated_cpmk

      expect(d.mode).toBe('weighted')
      expect(d.total_bobot).toBe(100)
      expect(d.distribusi).toHaveLength(4)

      const nilai = byId(d.distribusi)

      expect(nilai.CPM1).toBeCloseTo(34, 2) // 85 * 0.40
      expect(nilai.CPM2).toBeCloseTo(25.5, 2) // 85 * 0.30
      expect(nilai.CPM3).toBeCloseTo(17, 2) // 85 * 0.20
      expect(nilai.CPM4).toBeCloseTo(8.5, 2) // 85 * 0.10
      expect(d.distribusi.reduce((s, x) => s + x.nilai, 0)).toBeCloseTo(85, 2)
    })

    it('should normalize and keep Σ = nilai_akhir when total bobot ≠ 100% (with rounding remainder)', async () => {
      await seedBobot({ CPM1: 7, CPM2: 11, CPM3: 13, CPM4: 4 }) // total 35, tidak habis dibagi

      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({ nim: testMahasiswa.nim, id_mk_periode: wMkPeriodeId, nilai_akhir: 85 })

      expect(response.statusCode).toBe(201)

      const d = response.body.data.auto_generated_cpmk

      expect(d.mode).toBe('weighted')
      expect(d.total_bobot).toBe(35)
      expect(d.distribusi.reduce((s, x) => s + x.nilai, 0)).toBeCloseTo(85, 2)

      // Verifikasi langsung di DB: Σ nilai_cpmk persis = nilai_akhir
      const rows = await pool.query(
        'SELECT nilai FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2',
        [testMahasiswa.nim, wMkPeriodeId],
      )

      expect(rows.rows).toHaveLength(4)
      const dbSum = rows.rows.reduce((s, r) => s + parseFloat(r.nilai), 0)

      expect(dbSum).toBeCloseTo(85, 2)
    })

    it('should give the highest nilai to the CPMK with the highest bobot', async () => {
      await seedBobot({ CPM1: 40, CPM2: 30, CPM3: 20, CPM4: 10 })

      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({ nim: testMahasiswa.nim, id_mk_periode: wMkPeriodeId, nilai_akhir: 85 })

      const nilai = byId(response.body.data.auto_generated_cpmk.distribusi)

      expect(nilai.CPM1).toBeGreaterThan(nilai.CPM2)
      expect(nilai.CPM2).toBeGreaterThan(nilai.CPM3)
      expect(nilai.CPM3).toBeGreaterThan(nilai.CPM4)
    })

    it('should reject with 400 when bobot is only partially defined (rollback)', async () => {
      await seedBobot({ CPM1: 40, CPM2: 30, CPM3: 30 }) // CPM4 tanpa bobot

      const response = await request(app)
        .post('/api/add/nilai-mk')
        .send({ nim: testMahasiswa.nim, id_mk_periode: wMkPeriodeId, nilai_akhir: 85 })

      expect(response.statusCode).toBe(400)
      expect(response.body.message).toContain('CPM4')

      // nilai_mk tidak boleh terbuat (rollback)
      const check = await pool.query(
        'SELECT * FROM nilai_mk WHERE nim = $1 AND id_mk_periode = $2',
        [testMahasiswa.nim, wMkPeriodeId],
      )

      expect(check.rows).toHaveLength(0)
    })

    it('should recalculate by weight on update (PUT)', async () => {
      await seedBobot({ CPM1: 40, CPM2: 30, CPM3: 20, CPM4: 10 })

      await request(app)
        .post('/api/add/nilai-mk')
        .send({ nim: testMahasiswa.nim, id_mk_periode: wMkPeriodeId, nilai_akhir: 85 })

      const response = await request(app)
        .put(`/api/update/nilai-mk/${testMahasiswa.nim}/${wMkPeriodeId}`)
        .send({ nilai_akhir: 90 })

      expect(response.statusCode).toBe(200)

      const d = response.body.data.recalculated_cpmk

      expect(d.mode).toBe('weighted')

      const nilai = byId(d.distribusi)

      expect(nilai.CPM1).toBeCloseTo(36, 2) // 90 * 0.40
      expect(nilai.CPM2).toBeCloseTo(27, 2) // 90 * 0.30
      expect(nilai.CPM3).toBeCloseTo(18, 2) // 90 * 0.20
      expect(nilai.CPM4).toBeCloseTo(9, 2) // 90 * 0.10
      expect(d.distribusi.reduce((s, x) => s + x.nilai, 0)).toBeCloseTo(90, 2)
    })
  })
})
