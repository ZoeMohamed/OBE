const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('Mata Kuliah (MK) API Endpoints', () => {
  let createdMkId

  const testMk = {

    // ADDED kode_mk FIELD
    kode_mk: 'DP-001',
    nama_mk: 'Dasar Pemrograman',
    deskripsi: 'Mempelajari dasar-dasar algoritma dan pemrograman.',
  }

  const updatedMkData = {
    // ADDED kode_mk FIELD
    kode_mk: 'DP-001',
    nama_mk: 'Pemrograman Lanjutan',
    deskripsi: 'Mempelajari struktur data dan paradigma OOP.',
  }

  beforeAll(async () => {
    await deleteDataInDB()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  const deleteDataInDB = async () => {
    const query = 'DELETE FROM mk WHERE kode_mk = $1'

    await pool.query(query, [testMk.kode_mk])
  }

  // ===========================================
  // POST /api/add/mata-kuliah
  // ===========================================
  describe('POST /api/add/mata-kuliah', () => {
    it('should create a new MK successfully (201)', async () => {
      const response = await request(app)
        .post('/api/add/mata-kuliah')
        .send(testMk)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.kode_mk).toBe(testMk.kode_mk) // Check kode_mk
      expect(response.body.data.nama_mk).toBe(testMk.nama_mk)
      expect(response.body.data.deskripsi).toBe(testMk.deskripsi)

    })

    // ADDED: Test for missing kode_mk
    it('should fail with 400 if a required field is missing (kode_mk)', async () => {
      const response = await request(app)
        .post('/api/add/mata-kuliah')
        .send({ nama_mk: 'Missing Kode', deskripsi: 'Desc' }) // Missing kode_mk

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors.some(err => err.msg === 'kode_mk is required.')).toBe(true)
    })

    it('should fail with 400 if a required field is missing (nama_mk)', async () => {
      const response = await request(app)
        .post('/api/add/mata-kuliah')
        .send({ kode_mk: 'MK-FAIL', deskripsi: 'Missing name' }) // Missing nama_mk

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors[0].msg).toBe('nama_mk is required.')
    })
  })

  // ===========================================
  // GET /api/list/mata-kuliah
  // ===========================================
  describe('GET /api/list/mata-kuliah', () => {
    it('should get all MKs (200)', async () => {
      const response = await request(app).get('/api/list/mata-kuliah')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data.some(mk => mk.id === createdMkId)).toBe(true)
    })
  })

  // ===========================================
  // GET /api/view/mata-kuliah/:id
  // ===========================================
  describe('GET /api/view/mata-kuliah/:id', () => {
    it('should get an MK by ID (200)', async () => {
      const response = await request(app).get(`/api/view/mata-kuliah/${testMk.kode_mk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should fail with 404 if MK not found', async () => {
      const response = await request(app).get(`/api/view/mata-kuliah/${testMk.kode_mk}sdf`)

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('Mata Kuliah not found.')
    })
  })

  // ===========================================
  // PUT /api/update/mata-kuliah/:id
  // ===========================================
  describe('PUT /api/update/mata-kuliah/:id', () => {
    it('should update an MK successfully (200)', async () => {
      const response = await request(app)
        .put(`/api/update/mata-kuliah/${testMk.kode_mk}`)
        .send(updatedMkData) // Send the updated data with kode_mk

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.kode_mk).toBe(updatedMkData.kode_mk) // Check updated kode_mk
      expect(response.body.data.deskripsi).toBe(updatedMkData.deskripsi)
      expect(response.body.data.nama_mk).toBe(updatedMkData.nama_mk)
    })
    it('should fail with 404 if MK to update is not found', async () => {
      const response = await request(app)
        .put(`/api/update/mata-kuliah/${testMk.kode_mk}df`)
        .send(updatedMkData)

      expect(response.statusCode).toBe(404)
    })

    // ADDED: Test for missing kode_mk in update body
    it('should fail with 400 if required body data is missing (kode_mk)', async () => {
      const response = await request(app)
        .put(`/api/update/mata-kuliah/${testMk.kode_mk}`)
        .send({ nama_mk: 'Valid Name', deskripsi: 'Valid Desc' }) // Missing kode_mk

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors.some(err => err.msg === 'kode_mk is required.')).toBe(true)
    })

    it('should fail with 400 if required body data is missing (deskripsi)', async () => {
      const response = await request(app)
        .put(`/api/update/mata-kuliah/${testMk.kode_mk}`)
        .send({ kode_mk: 'DP-001', nama_mk: 'Missing description' })

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors.some(err => err.msg === 'deskripsi is required.')).toBe(true)
    })
  })

  // ===========================================
  // DELETE /api/delete/mata-kuliah/:id
  // ===========================================
  describe('DELETE /api/delete/mata-kuliah/:kode_mk', () => {
    it('should delete an MK successfully (200)', async () => {
      const response = await request(app).delete(`/api/delete/mata-kuliah/${testMk.kode_mk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toBe('Mata Kuliah deleted successfully.')
    })

    it('should fail with 404 if MK to delete is not found', async () => {
      const response = await request(app).delete(`/api/delete/mata-kuliah/${testMk.kode_mk}`) // Try to delete again

      expect(response.statusCode).toBe(404)
    })
  })
})
