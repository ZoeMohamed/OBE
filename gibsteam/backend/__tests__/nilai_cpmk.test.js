const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('NILAI_CPMK API Endpoints', () => {
  const testMahasiswa = {
    nim: '24060120888888',
    nama: 'Mahasiswa Nilai CPMK Test',
  }

  const testPl = {
    id_pl: 'PL-NC',
    deskripsi: 'PL Nilai CPMK Test',
  }

  const testCpl = {
    id_cpl: 'CPL-NC',
    deskripsi: 'CPL Nilai CPMK Test',
    id_pl: 'PL-NC',
  }

  const testCpmk = {
    id_cpmk: 'CPMK-NC',
    deskripsi: 'CPMK Nilai Test',
    id_cpl: 'CPL-NC',
  }

  const testKurikulum = {
    id_kurikulum: 'KUR-NC',
    nama_kurikulum: 'Kurikulum Nilai CPMK Test',
    tahun_mulai: 2024,
    jumlah_sks_minimal: 144,
  }

  const testMk = {
    kode_mk: 'MKNC001',
    nama_mk: 'MK Nilai CPMK Test',
    deskripsi: 'Deskripsi MK Test',
  }

  const testPeriode = {
    id_periode: '20248',
  }

  const testMkPeriode = {
    id_kurikulum: 'KUR-NC',
    kode_mk: 'MKNC001',
    id_periode: '20248',
    sks: 3,
    jenis_mk: 'Wajib',
  }

  const testNilaiCpmk = {
    nilai: 85.5,
  }

  const updatedNilaiCpmk = {
    nilai: 92.0,
  }

  let createdMkPeriodeId

  const deleteDataInDB = async () => {
    try {
      // Delete in correct order (child -> parent)
      // Step 1: Get mk_periode id first
      const mkPeriodeResult = await pool.query(
        'SELECT id_mk_periode FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode],
      )

      if (mkPeriodeResult.rows.length > 0) {
        const mkPeriodeId = mkPeriodeResult.rows[0].id_mk_periode

        // Delete nilai_cpmk
        await pool.query(
          'DELETE FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2',
          [testMahasiswa.nim, mkPeriodeId],
        )
      }

      // Delete other test data
      await pool.query('DELETE FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode])
      await pool.query('DELETE FROM mahasiswa WHERE nim = $1', [testMahasiswa.nim])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk.id_cpmk])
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

    // Create dependencies
    await request(app).post('/api/add/mahasiswa').send(testMahasiswa)
    await request(app).post('/api/add/pl').send(testPl)
    await request(app).post('/api/add/cpl').send(testCpl)
    await request(app).post('/api/add/cpmk').send(testCpmk)
    await request(app).post('/api/add/kurikulum').send(testKurikulum)
    await request(app).post('/api/add/mata-kuliah').send(testMk)
    await request(app).post('/api/add/periode').send(testPeriode)

    const mkPeriodeRes = await request(app).post('/api/add/mk-periode').send(testMkPeriode)

    createdMkPeriodeId = mkPeriodeRes.body.data.id_mk_periode
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  describe('POST /api/add/nilai-cpmk', () => {
    it('should create a new Nilai CPMK', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
          nilai: testNilaiCpmk.nilai,
        })

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nim).toBe(testMahasiswa.nim)
      expect(response.body.data.id_mk_periode).toBe(createdMkPeriodeId)
      expect(response.body.data.id_cpmk).toBe(testCpmk.id_cpmk)
      expect(parseFloat(response.body.data.nilai)).toBe(testNilaiCpmk.nilai)
    })

    it('should fail if combination already exists', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
          nilai: testNilaiCpmk.nilai,
        })

      expect(response.statusCode).toBe(409)
    })

    it('should fail with missing nim', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
          nilai: 85,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing id_mk_periode', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_cpmk: testCpmk.id_cpmk,
          nilai: 85,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing id_cpmk', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: createdMkPeriodeId,
          nilai: 85,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing nilai', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with nilai < 0', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: '24060120777777',
          id_mk_periode: 999,
          id_cpmk: 'CPMK-XX',
          nilai: -5,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with nilai > 100', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: '24060120777777',
          id_mk_periode: 999,
          id_cpmk: 'CPMK-XX',
          nilai: 105,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail if mahasiswa not found', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: '00000000000000',
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
          nilai: 85,
        })

      expect(response.statusCode).toBe(404)
    })

    it('should fail if mk_periode not found', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: 999999,
          id_cpmk: testCpmk.id_cpmk,
          nilai: 85,
        })

      expect(response.statusCode).toBe(404)
    })

    it('should fail if cpmk not found', async () => {
      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: 'CPND',
          nilai: 85,
        })

      expect(response.statusCode).toBe(404)
    })

    it('should accept nilai = 0', async () => {
      const testCpmk2 = {
        id_cpmk: 'CPMK-NC2',
        deskripsi: 'CPMK Test 2',
        id_cpl: testCpl.id_cpl,
      }

      await request(app).post('/api/add/cpmk').send(testCpmk2)

      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk2.id_cpmk,
          nilai: 0,
        })

      expect(response.statusCode).toBe(201)
      expect(parseFloat(response.body.data.nilai)).toBe(0)

      // Cleanup
      await pool.query('DELETE FROM nilai_cpmk WHERE id_cpmk = $1', [testCpmk2.id_cpmk])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk2.id_cpmk])
    })

    it('should accept nilai = 100', async () => {
      const testCpmk3 = {
        id_cpmk: 'CPMK-NC3',
        deskripsi: 'CPMK Test 3',
        id_cpl: testCpl.id_cpl,
      }

      await request(app).post('/api/add/cpmk').send(testCpmk3)

      const response = await request(app)
        .post('/api/add/nilai-cpmk')
        .send({
          nim: testMahasiswa.nim,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk3.id_cpmk,
          nilai: 100,
        })

      expect(response.statusCode).toBe(201)
      expect(parseFloat(response.body.data.nilai)).toBe(100)

      // Cleanup
      await pool.query('DELETE FROM nilai_cpmk WHERE id_cpmk = $1', [testCpmk3.id_cpmk])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk3.id_cpmk])
    })
  })

  describe('GET /api/list/nilai-cpmk', () => {
    it('should get all Nilai CPMK', async () => {
      const response = await request(app).get('/api/list/nilai-cpmk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })

    it('should filter by nim', async () => {
      const response = await request(app)
        .get('/api/list/nilai-cpmk')
        .query({ nim: testMahasiswa.nim })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].nim).toBe(testMahasiswa.nim)
    })

    it('should filter by id_mk_periode', async () => {
      const response = await request(app)
        .get('/api/list/nilai-cpmk')
        .query({ id_mk_periode: createdMkPeriodeId })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_mk_periode).toBe(createdMkPeriodeId)
    })

    it('should filter by id_cpmk', async () => {
      const response = await request(app)
        .get('/api/list/nilai-cpmk')
        .query({ id_cpmk: testCpmk.id_cpmk })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_cpmk).toBe(testCpmk.id_cpmk)
    })
  })

  describe('GET /api/view/nilai-cpmk/:nim/:id_mk_periode/:id_cpmk', () => {
    it('should get a Nilai CPMK by composite key', async () => {
      const response = await request(app)
        .get(`/api/view/nilai-cpmk/${testMahasiswa.nim}/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nim).toBe(testMahasiswa.nim)
      expect(response.body.data.id_mk_periode).toBe(createdMkPeriodeId)
      expect(response.body.data.id_cpmk).toBe(testCpmk.id_cpmk)
    })

    it('should fail if Nilai CPMK not found', async () => {
      const response = await request(app)
        .get('/api/view/nilai-cpmk/00000000000000/999999/CPUND')

      expect(response.statusCode).toBe(404)
    })

    it('should fail with invalid nim format', async () => {
      const response = await request(app)
        .get(`/api/view/nilai-cpmk/invalid/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(400)
    })
  })

  describe('PUT /api/update/nilai-cpmk/:nim/:id_mk_periode/:id_cpmk', () => {
    it('should update a Nilai CPMK', async () => {
      const response = await request(app)
        .put(`/api/update/nilai-cpmk/${testMahasiswa.nim}/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send(updatedNilaiCpmk)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(parseFloat(response.body.data.nilai)).toBe(updatedNilaiCpmk.nilai)
    })

    it('should fail if Nilai CPMK not found', async () => {
      const response = await request(app)
        .put('/api/update/nilai-cpmk/00000000000000/999999/COUND')
        .send(updatedNilaiCpmk)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with missing nilai', async () => {
      const response = await request(app)
        .put(`/api/update/nilai-cpmk/${testMahasiswa.nim}/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send({})

      expect(response.statusCode).toBe(400)
    })

    it('should fail with nilai < 0', async () => {
      const response = await request(app)
        .put(`/api/update/nilai-cpmk/${testMahasiswa.nim}/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send({ nilai: -10 })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with nilai > 100', async () => {
      const response = await request(app)
        .put(`/api/update/nilai-cpmk/${testMahasiswa.nim}/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send({ nilai: 110 })

      expect(response.statusCode).toBe(400)
    })
  })

  describe('DELETE /api/delete/nilai-cpmk/:nim/:id_mk_periode/:id_cpmk', () => {
    it('should delete a Nilai CPMK', async () => {
      const response = await request(app)
        .delete(`/api/delete/nilai-cpmk/${testMahasiswa.nim}/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should fail if Nilai CPMK not found', async () => {
      const response = await request(app)
        .delete('/api/delete/nilai-cpmk/00000000000000/999999/CPMK-NO')

      expect(response.statusCode).toBe(404)
    })

    it('should fail with invalid nim format', async () => {
      const response = await request(app)
        .delete(`/api/delete/nilai-cpmk/invalid/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(400)
    })
  })
})
