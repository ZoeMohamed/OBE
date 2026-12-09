const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('Kurikulum API Endpoints', () => {
  const testKurikulum = {
    id_kurikulum: 'KUR-TEST',
    nama_kurikulum: 'Kurikulum Pengujian',
    tahun_mulai: 2021,
    jumlah_sks_minimal: 144,
  }

  const updatedKurikulumData = {
    nama_kurikulum: 'Kurikulum Pengujian Updated',
    tahun_mulai: 2022,
    jumlah_sks_minimal: 150,
  }

  const deleteDataInDB = async () => {
    const query = 'DELETE FROM kurikulum WHERE id_kurikulum = $1'

    await pool.query(query, [testKurikulum.id_kurikulum])
  }

  beforeAll(async () => {
    await deleteDataInDB()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  // ===========================================
  // POST /api/add/kurikulum
  // ===========================================
  describe('POST /api/add/kurikulum', () => {
    it('should create a new Kurikulum successfully (201)', async () => {
      const response = await request(app)
        .post('/api/add/kurikulum')
        .send(testKurikulum)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_kurikulum).toBe(testKurikulum.id_kurikulum)
      expect(response.body.message).toBe('Kurikulum created successfully.')
    })

    it('should fail with 409 if id_kurikulum already exists', async () => {
      const response = await request(app)
        .post('/api/add/kurikulum')
        .send(testKurikulum)

      expect(response.statusCode).toBe(409)
      expect(response.body.message).toBe('Kurikulum with this ID already exists.')
    })

    it('should fail with 400 if a required field is missing (nama_kurikulum)', async () => {
      // Menghilangkan nama_kurikulum
      const { nama_kurikulum, ...invalidData } = testKurikulum
      const response = await request(app)
        .post('/api/add/kurikulum')
        .send(invalidData)

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
    })
  })

  // ===========================================
  // GET /api/list/kurikulum
  // ===========================================
  describe('GET /api/list/kurikulum', () => {
    it('should get all Kurikulum (200)', async () => {
      const response = await request(app).get('/api/list/kurikulum')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      // Memastikan data yang baru dibuat ada di daftar
      expect(response.body.data.some(k => k.id_kurikulum === testKurikulum.id_kurikulum)).toBe(true)
    })
  })

  // ===========================================
  // GET /api/view/kurikulum/:id_kurikulum
  // ===========================================
  describe('GET /api/view/kurikulum/:id_kurikulum', () => {
    it('should get a Kurikulum by ID (200)', async () => {
      const response = await request(app).get(`/api/view/kurikulum/${testKurikulum.id_kurikulum}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_kurikulum).toBe(testKurikulum.id_kurikulum)
    })

    it('should fail with 404 if Kurikulum not found', async () => {
      const response = await request(app).get('/api/view/kurikulum/KUR-NOTFOUND')

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('Kurikulum not found.')
    })
  })

  // ===========================================
  // PUT /api/update/kurikulum/:id_kurikulum
  // ===========================================
  describe('PUT /api/update/kurikulum/:id_kurikulum', () => {
    it('should update a Kurikulum successfully (200)', async () => {
      const response = await request(app)
        .put(`/api/update/kurikulum/${testKurikulum.id_kurikulum}`)
        .send(updatedKurikulumData)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nama_kurikulum).toBe(updatedKurikulumData.nama_kurikulum)
      expect(response.body.data.jumlah_sks_minimal).toBe(updatedKurikulumData.jumlah_sks_minimal)
    })

    it('should fail with 404 if Kurikulum to update is not found', async () => {
      const response = await request(app)
        .put('/api/update/kurikulum/KUR-NOTFOUND')
        .send(updatedKurikulumData)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with 400 if required body data is missing (nama_kurikulum)', async () => {
      const { nama_kurikulum, ...invalidData } = updatedKurikulumData
      const response = await request(app)
        .put(`/api/update/kurikulum/${testKurikulum.id_kurikulum}`)
        .send(invalidData)

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors[0].msg).toBe('nama_kurikulum is required.')
    })
  })

  // ===========================================
  // DELETE /api/delete/kurikulum/:id_kurikulum
  // ===========================================
  describe('DELETE /api/delete/kurikulum/:id_kurikulum', () => {
    it('should delete a Kurikulum successfully (200)', async () => {
      const response = await request(app).delete(`/api/delete/kurikulum/${testKurikulum.id_kurikulum}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toBe('Kurikulum deleted successfully.')
    })

    it('should fail with 404 if Kurikulum to delete is not found', async () => {
      const response = await request(app).delete(`/api/delete/kurikulum/${testKurikulum.id_kurikulum}`)

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('Kurikulum not found.')
    })
  })
})
