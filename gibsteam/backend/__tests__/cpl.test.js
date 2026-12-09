const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('CPL API Endpoints', () => {
  const testPl = {
    id_pl: 'PL-PARENT',
    deskripsi: 'Parent PL for CPL Testing',
  }

  const testCpl = {
    id_cpl: 'CPL-TEST',
    deskripsi: 'Test CPL Description',
    id_pl: testPl.id_pl,
  }

  const updatedCplData = {
    deskripsi: 'Updated CPL Description',
    id_pl: testPl.id_pl,
  }

  const deleteDataInDB = async () => {
    const queryCpl = 'DELETE FROM cpl WHERE id_cpl = $1'
    const queryPl = 'DELETE FROM pl WHERE id_pl = $1'

    await pool.query(queryCpl, [testCpl.id_cpl])
    await pool.query(queryPl, [testPl.id_pl])
  }

  const createTestPl = async () => {
    const plModel = require('../src/features/pl/pl.model')

    await plModel.create(testPl)
  }

  beforeAll(async () => {
    await deleteDataInDB()
    await createTestPl()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  // ===========================================
  // POST /api/add/cpl
  // ===========================================
  describe('POST /api/add/cpl', () => {
    it('should create a new CPL successfully', async () => {
      const response = await request(app)
        .post('/api/add/cpl')
        .send(testCpl)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_cpl).toBe(testCpl.id_cpl)
      expect(response.body.data.id_pl).toBe(testPl.id_pl)
    })

    it('should fail with 409 if id_cpl already exists', async () => {
      const response = await request(app)
        .post('/api/add/cpl')
        .send(testCpl)

      expect(response.statusCode).toBe(409)
    })

    it('should fail with 400 if a required field is missing (e.g., deskripsi)', async () => {
      const response = await request(app)
        .post('/api/add/cpl')
        .send({ id_cpl: 'CPL-FAIL', id_pl: testPl.id_pl })

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
    })
  })

  // ===========================================
  // GET /api/list/cpl & GET /api/list/cpl?id_pl
  // ===========================================
  describe('GET /api/list/cpl', () => {
    it('should get all CPLs', async () => {
      const response = await request(app).get('/api/list/cpl')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should get CPLs filtered by parent PL ID', async () => {
      const response = await request(app).get(`/api/list/cpl?id_pl=${testPl.id_pl}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBe(1)
      expect(response.body.data[0].id_cpl).toBe(testCpl.id_cpl)
    })
  })

  // ===========================================
  // GET /api/view/cpl/:id_cpl
  // ===========================================
  describe('GET /api/view/cpl/:id_cpl', () => {
    it('should get a CPL by id', async () => {
      const response = await request(app).get(`/api/view/cpl/${testCpl.id_cpl}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_cpl).toBe(testCpl.id_cpl)
    })

    it('should fail with 404 if CPL not found', async () => {
      const response = await request(app).get('/api/view/cpl/CPL-NOT')

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('CPL not found.')
    })
  })

  // ===========================================
  // PUT /api/update/cpl/:id_cpl
  // ===========================================
  describe('PUT /api/update/cpl/:id_cpl', () => {
    it('should update a CPL successfully', async () => {
      const response = await request(app)
        .put(`/api/update/cpl/${testCpl.id_cpl}`)
        .send(updatedCplData)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.deskripsi).toBe(updatedCplData.deskripsi)
    })

    it('should fail with 404 if CPL to update is not found', async () => {
      const response = await request(app)
        .put('/api/update/cpl/CPL-NOT')
        .send(updatedCplData)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with 400 if required body data is missing', async () => {
      const response = await request(app)
        .put(`/api/update/cpl/${testCpl.id_cpl}`)
        .send({ id_cpl: testCpl.id_cpl })

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
    })

    it('should fail with 404 if the new parent PL (id_pl) does not exist', async () => {
      const response = await request(app)
        .put(`/api/update/cpl/${testCpl.id_cpl}`)
        .send({ deskripsi: 'New Desc', id_pl: 'PL-NON-2' })

      expect(response.statusCode).toBe(404)
    })
  })

  // ===========================================
  // DELETE /api/delete/cpl/:id_cpl
  // ===========================================
  describe('DELETE /api/delete/cpl/:id_cpl', () => {
    it('should delete a CPL successfully', async () => {
      const response = await request(app).delete(`/api/delete/cpl/${testCpl.id_cpl}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should fail with 404 if CPL to delete is not found', async () => {
      const response = await request(app).delete(`/api/delete/cpl/${testCpl.id_cpl}`)

      expect(response.statusCode).toBe(404)
    })
  })
})
