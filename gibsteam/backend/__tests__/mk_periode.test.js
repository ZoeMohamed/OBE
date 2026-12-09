const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('MK_PERIODE API Endpoints', () => {
  const testKurikulum = {
    id_kurikulum: 'KUR-TEST',
    nama_kurikulum: 'Kurikulum Test',
    tahun_mulai: 2024,
    jumlah_sks_minimal: 144,
  }

  const testMk = {
    kode_mk: 'MKPT001',
    nama_mk: 'MK Periode Test',
    deskripsi: 'Deskripsi MK Test',
  }

  const testPeriode = {
    id_periode: '20241',
  }

  const testMkPeriode = {
    id_kurikulum: 'KUR-TEST',
    kode_mk: 'MKPT001',
    id_periode: '20241',
    sks: 3,
    jenis_mk: 'Wajib',
  }

  const updatedMkPeriode = {
    sks: 4,
    jenis_mk: 'Pilihan',
  }

  let createdMkPeriodeId

  const deleteDataInDB = async () => {
    await pool.query('DELETE FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
      [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode])
    await pool.query('DELETE FROM kurikulum WHERE id_kurikulum = $1', [testKurikulum.id_kurikulum])
    await pool.query('DELETE FROM mk WHERE kode_mk = $1', [testMk.kode_mk])
    await pool.query('DELETE FROM periode WHERE id_periode = $1', [testPeriode.id_periode])
  }

  beforeAll(async () => {
    await deleteDataInDB()

    await request(app).post('/api/add/kurikulum').send(testKurikulum)
    await request(app).post('/api/add/mata-kuliah').send(testMk)
    await request(app).post('/api/add/periode').send(testPeriode)
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  describe('POST /api/add/mk-periode', () => {
    it('should create a new MK Periode', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send(testMkPeriode)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_kurikulum).toBe(testMkPeriode.id_kurikulum)
      expect(response.body.data.kode_mk).toBe(testMkPeriode.kode_mk)
      expect(response.body.data.id_periode).toBe(testMkPeriode.id_periode)
      expect(response.body.data.sks).toBe(testMkPeriode.sks)
      expect(response.body.data.jenis_mk).toBe(testMkPeriode.jenis_mk)

      createdMkPeriodeId = response.body.data.id_mk_periode
    })

    it('should fail if combination already exists', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send(testMkPeriode)

      expect(response.statusCode).toBe(409)
    })

    it('should fail with missing id_kurikulum', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          kode_mk: testMk.kode_mk,
          id_periode: testPeriode.id_periode,
          sks: 3,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing kode_mk', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: testKurikulum.id_kurikulum,
          id_periode: testPeriode.id_periode,
          sks: 3,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing id_periode', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: testKurikulum.id_kurikulum,
          kode_mk: testMk.kode_mk,
          sks: 3,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing sks', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: testKurikulum.id_kurikulum,
          kode_mk: testMk.kode_mk,
          id_periode: testPeriode.id_periode,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with invalid sks (too low)', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: 'KUR-NEW',
          kode_mk: 'MK-NEW',
          id_periode: '20242',
          sks: 0,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with invalid sks (too high)', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: 'KUR-NEW',
          kode_mk: 'MK-NEW',
          id_periode: '20242',
          sks: 15,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail if kurikulum not found', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: 'KU-NOTF',
          kode_mk: testMk.kode_mk,
          id_periode: testPeriode.id_periode,
          sks: 3,
        })

      expect(response.statusCode).toBe(404)
    })

    it('should fail if mk not found', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: testKurikulum.id_kurikulum,
          kode_mk: 'M-ND',
          id_periode: testPeriode.id_periode,
          sks: 3,
        })

      expect(response.statusCode).toBe(404)
    })

    it('should fail if periode not found', async () => {
      const response = await request(app)
        .post('/api/add/mk-periode')
        .send({
          id_kurikulum: testKurikulum.id_kurikulum,
          kode_mk: testMk.kode_mk,
          id_periode: '99999',
          sks: 3,
        })

      expect(response.statusCode).toBe(404)
    })

    it('should create MK Periode without jenis_mk (optional)', async () => {
      const testMkPeriode2 = {
        id_kurikulum: testKurikulum.id_kurikulum,
        kode_mk: testMk.kode_mk,
        id_periode: '20242',
        sks: 2,
      }

      // Create periode first
      await request(app).post('/api/add/periode').send({ id_periode: '20242' })

      const response = await request(app)
        .post('/api/add/mk-periode')
        .send(testMkPeriode2)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)

      // Cleanup
      await pool.query('DELETE FROM mk_periode WHERE id_periode = $1', ['20242'])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', ['20242'])
    })
  })

  describe('GET /api/list/mk-periode', () => {
    it('should get all MK Periode', async () => {
      const response = await request(app).get('/api/list/mk-periode')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })

    it('should filter by id_kurikulum', async () => {
      const response = await request(app)
        .get('/api/list/mk-periode')
        .query({ id_kurikulum: testKurikulum.id_kurikulum })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_kurikulum).toBe(testKurikulum.id_kurikulum)
    })

    it('should filter by kode_mk', async () => {
      const response = await request(app)
        .get('/api/list/mk-periode')
        .query({ kode_mk: testMk.kode_mk })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].kode_mk).toBe(testMk.kode_mk)
    })

    it('should filter by id_periode', async () => {
      const response = await request(app)
        .get('/api/list/mk-periode')
        .query({ id_periode: testPeriode.id_periode })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_periode).toBe(testPeriode.id_periode)
    })
  })

  describe('GET /api/view/mk-periode/:id_mk_periode', () => {
    it('should get a MK Periode by id', async () => {
      const response = await request(app)
        .get(`/api/view/mk-periode/${createdMkPeriodeId}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_mk_periode).toBe(createdMkPeriodeId)
      expect(response.body.data.id_kurikulum).toBe(testMkPeriode.id_kurikulum)
    })

    it('should fail if MK Periode not found', async () => {
      const response = await request(app).get('/api/view/mk-periode/999999')

      expect(response.statusCode).toBe(404)
    })

    it('should fail with invalid id format', async () => {
      const response = await request(app).get('/api/view/mk-periode/invalid')

      expect(response.statusCode).toBe(400)
    })
  })

  describe('PUT /api/update/mk-periode/:id_mk_periode', () => {
    it('should update a MK Periode', async () => {
      const response = await request(app)
        .put(`/api/update/mk-periode/${createdMkPeriodeId}`)
        .send(updatedMkPeriode)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.sks).toBe(updatedMkPeriode.sks)
      expect(response.body.data.jenis_mk).toBe(updatedMkPeriode.jenis_mk)
    })

    it('should fail if MK Periode not found', async () => {
      const response = await request(app)
        .put('/api/update/mk-periode/999999')
        .send(updatedMkPeriode)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with missing sks', async () => {
      const response = await request(app)
        .put(`/api/update/mk-periode/${createdMkPeriodeId}`)
        .send({ jenis_mk: 'Wajib' })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with invalid sks', async () => {
      const response = await request(app)
        .put(`/api/update/mk-periode/${createdMkPeriodeId}`)
        .send({ sks: 0, jenis_mk: 'Wajib' })

      expect(response.statusCode).toBe(400)
    })

    it('should update with only sks (jenis_mk optional)', async () => {
      const response = await request(app)
        .put(`/api/update/mk-periode/${createdMkPeriodeId}`)
        .send({ sks: 3 })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.sks).toBe(3)
    })
  })

  describe('DELETE /api/delete/mk-periode/:id_mk_periode', () => {
    it('should delete a MK Periode', async () => {
      const response = await request(app)
        .delete(`/api/delete/mk-periode/${createdMkPeriodeId}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should fail if MK Periode not found', async () => {
      const response = await request(app)
        .delete('/api/delete/mk-periode/999999')

      expect(response.statusCode).toBe(404)
    })

    it('should fail with invalid id format', async () => {
      const response = await request(app)
        .delete('/api/delete/mk-periode/invalid')

      expect(response.statusCode).toBe(400)
    })
  })
})
