const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('Kurikulum-MK API Endpoints', () => {
  const testKurikulum = {
    id_kurikulum: 'K-TEST',
    nama_kurikulum: 'Kurikulum Test',
    tahun_mulai: 2025,
    jumlah_sks_minimal: 144,
  }
  const testMk = {
    kode_mk: 'MK-TEST',
    nama_mk: 'MK Test',
    deskripsi: 'Deskripsi MK Test',
  }

  const testKurikulumMk = {
    id_kurikulum: testKurikulum.id_kurikulum,
    kode_mk: testMk.kode_mk,
    sks: 3,
    semester: 1,
  }

  const updatedData = {
    sks: 4,
    semester: 2,
  }

  const createParents = async () => {
    await pool.query('INSERT INTO kurikulum(id_kurikulum, nama_kurikulum, tahun_mulai, jumlah_sks_minimal) VALUES ($1, $2, $3, $4) ON CONFLICT DO NOTHING',
      [testKurikulum.id_kurikulum, testKurikulum.nama_kurikulum, testKurikulum.tahun_mulai, testKurikulum.jumlah_sks_minimal])

    await pool.query('INSERT INTO mk(kode_mk, nama_mk, deskripsi) VALUES ($1, $2, $3) ON CONFLICT DO NOTHING',
      [testMk.kode_mk, testMk.nama_mk, testMk.deskripsi])
  }

  const deleteData = async () => {
    await pool.query('DELETE FROM kurikulum_mk WHERE id_kurikulum = $1 AND kode_mk = $2', [testKurikulumMk.id_kurikulum, testKurikulumMk.kode_mk])
    await pool.query('DELETE FROM kurikulum WHERE id_kurikulum = $1', [testKurikulum.id_kurikulum])
    await pool.query('DELETE FROM mk WHERE kode_mk = $1', [testMk.kode_mk])
  }

  beforeAll(async () => {
    await deleteData() // Bersihkan sisa data lama (jika ada)
    await createParents() // Buat data parent
  })

  afterAll(async () => {
    await deleteData() // Bersihkan data setelah semua tes selesai
    await pool.end()
  })

  // ===========================================
  // POST /api/add/kurikulum-mk
  // ===========================================
  describe('POST /api/add/kurikulum-mk', () => {
    it('should create a new Kurikulum-MK association successfully (201)', async () => {
      const response = await request(app)
        .post('/api/add/kurikulum-mk')
        .send(testKurikulumMk)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_kurikulum).toBe(testKurikulumMk.id_kurikulum)
      expect(response.body.data.kode_mk).toBe(testKurikulumMk.kode_mk)
      expect(response.body.data.sks).toBe(testKurikulumMk.sks)
    })

    it('should fail with 409 if association already exists', async () => {
      const response = await request(app)
        .post('/api/add/kurikulum-mk')
        .send(testKurikulumMk)

      expect(response.statusCode).toBe(409) // Prisma P2002 akan ditangkap sebagai 409
    })

    it('should fail with 400 if data is invalid (missing sks)', async () => {
      const { sks, ...invalidData } = testKurikulumMk

      invalidData.kode_mk = 'MK-TEST-2' // Ganti kode_mk agar tidak conflict

      const response = await request(app)
        .post('/api/add/kurikulum-mk')
        .send(invalidData)

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors).toEqual(expect.arrayContaining(['sks is required.']))
    })
  })

  // ===========================================
  // GET /api/list/kurikulum-mk
  // ===========================================
  describe('GET /api/list/kurikulum-mk', () => {
    it('should get all Kurikulum-MK associations (200)', async () => {
      const response = await request(app).get('/api/list/kurikulum-mk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.some(item => item.id_kurikulum === testKurikulumMk.id_kurikulum)).toBe(true)
    })

    it('should filter by id_kurikulum (200)', async () => {
      const response = await request(app).get(`/api/list/kurikulum-mk?id_kurikulum=${testKurikulumMk.id_kurikulum}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_kurikulum).toBe(testKurikulumMk.id_kurikulum)
    })
  })

  // ===========================================
  // PUT /api/update/kurikulum-mk/:id_kurikulum/:kode_mk
  // ===========================================
  describe('PUT /api/update/kurikulum-mk/:id_kurikulum/:kode_mk', () => {
    it('should update sks and semester successfully (200)', async () => {
      const response = await request(app)
        .put(`/api/update/kurikulum-mk/${testKurikulumMk.id_kurikulum}/${testKurikulumMk.kode_mk}`)
        .send(updatedData)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.sks).toBe(updatedData.sks)
      expect(response.body.data.semester).toBe(updatedData.semester)
    })

    it('should fail with 404 if association not found', async () => {
      const response = await request(app)
        .put(`/api/update/kurikulum-mk/${testKurikulumMk.id_kurikulum}/MK-NOTFOUN`)
        .send(updatedData)

      expect(response.statusCode).toBe(404)
    })
  })

  // ===========================================
  // DELETE /api/delete/kurikulum-mk/:id_kurikulum/:kode_mk
  // ===========================================
  describe('DELETE /api/delete/kurikulum-mk/:id_kurikulum/:kode_mk', () => {
    it('should delete the association successfully (200)', async () => {
      const response = await request(app)
        .delete(`/api/delete/kurikulum-mk/${testKurikulumMk.id_kurikulum}/${testKurikulumMk.kode_mk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toBe('Kurikulum-MK association deleted successfully.')
    })

    it('should fail with 404 if association to delete is not found', async () => {
      const response = await request(app)
        .delete(`/api/delete/kurikulum-mk/${testKurikulumMk.id_kurikulum}/${testKurikulumMk.kode_mk}`) // Hapus lagi

      expect(response.statusCode).toBe(404)
      // expect(response.body.message).toBe('Record not found.') // Error Prisma P2025
    })
  })
})
