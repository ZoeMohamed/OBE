const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('Badan Keilmuan (BK) API Endpoints', () => {
  const testBk = {
    id_bk: 'BK-T',
    nama: 'Badan Keilmuan Pengujian',
    deskripsi: 'Deskripsi untuk BK pengujian.',
  }

  const updatedBkData = {
    nama: 'Badan Keilmuan Terbaru',
    deskripsi: 'Deskripsi yang sudah diperbarui.',
  }

  beforeAll(async () => {
    await deleteDataInDB()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  const deleteDataInDB = async () => {
    const query = 'DELETE FROM bk WHERE id_bk = $1'

    await pool.query(query, [testBk.id_bk])
  }

  // ===========================================
  // POST /api/add/bk
  // ===========================================
  describe('POST /api/add/bk', () => {
    it('should create a new BK successfully (201)', async () => {
      const response = await request(app)
        .post('/api/add/bk')
        .send(testBk)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_bk).toBe(testBk.id_bk)
      expect(response.body.data.nama).toBe(testBk.nama)
      expect(response.body.message).toBe('BK created successfully.')
    })

    it('should fail with 409 if id_bk already exists', async () => {
      const response = await request(app)
        .post('/api/add/bk')
        .send(testBk)

      expect(response.statusCode).toBe(409)
    })

    it('should fail with 400 if a required field is missing (nama)', async () => {
      const { nama, ...invalidData } = testBk
      const response = await request(app)
        .post('/api/add/bk')
        .send(invalidData)

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors.some(err => err.msg === 'nama is required.')).toBe(true)
    })
  })

  // ===========================================
  // GET /api/list/bk
  // ===========================================
  describe('GET /api/list/bk', () => {
    it('should get all BK (200)', async () => {
      const response = await request(app).get('/api/list/bk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      // Memastikan data yang baru dibuat ada di daftar
      expect(response.body.data.some(k => k.id_bk === testBk.id_bk)).toBe(true)
    })
  })

  // ===========================================
  // GET /api/view/bk/:id_bk
  // ===========================================
  describe('GET /api/view/bk/:id_bk', () => {
    it('should get a BK by ID (200)', async () => {
      const response = await request(app).get(`/api/view/bk/${testBk.id_bk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_bk).toBe(testBk.id_bk)
    })

    it('should fail with 404 if BK not found', async () => {
      const response = await request(app).get('/api/view/bk/BK-NO')

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('BK not found.')
    })
  })

  // ===========================================
  // PUT /api/update/bk/:id_bk
  // ===========================================
  describe('PUT /api/update/bk/:id_bk', () => {
    it('should update a BK successfully (200)', async () => {
      const response = await request(app)
        .put(`/api/update/bk/${testBk.id_bk}`)
        .send(updatedBkData)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.nama).toBe(updatedBkData.nama)
      expect(response.body.data.deskripsi).toBe(updatedBkData.deskripsi)
    })

    it('should fail with 404 if BK to update is not found', async () => {
      const response = await request(app)
        .put('/api/update/bk/BK-NO')
        .send(updatedBkData)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with 400 if required body data is missing (nama)', async () => {
      const { nama, ...invalidData } = updatedBkData
      const response = await request(app)
        .put(`/api/update/bk/${testBk.id_bk}`)
        .send(invalidData)

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors.some(err => err.msg === 'nama is required.')).toBe(true)
    })
  })

  // ===========================================
  // DELETE /api/delete/bk/:id_bk
  // ===========================================
  describe('DELETE /api/delete/bk/:id_bk', () => {
    it('should delete a BK successfully (200)', async () => {
      const response = await request(app).delete(`/api/delete/bk/${testBk.id_bk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toBe('BK deleted successfully.')
    })

    it('should fail with 404 if BK to delete is not found', async () => {
      const response = await request(app).delete(`/api/delete/bk/${testBk.id_bk}`)

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('BK not found.')
    })
  })
})
