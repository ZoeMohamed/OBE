const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')
const plModel = require('../src/features/pl/pl.model')
const cplModel = require('../src/features/cpl/cpl.model')

describe('CPMK API Endpoints', () => {
  const testPl = {
    id_pl: 'PL-CPMK',
    deskripsi: 'Parent PL for CPMK Testing',
  }
  const testCpl = {
    id_cpl: 'CPL-CPMK',
    deskripsi: 'Parent CPL for CPMK Testing',
    id_pl: testPl.id_pl,
  }
  const testCpmk = {
    id_cpmk: 'CPMK-TEST',
    deskripsi: 'Test CPMK Description',
    id_cpl: testCpl.id_cpl,
  }
  const updatedCpmkData = {
    deskripsi: 'Updated CPMK Description',
    id_cpl: testCpl.id_cpl,
  }

  const createTestParents = async () => {
    await plModel.create(testPl)
    await cplModel.create(testCpl)
  }

  const deleteDataInDB = async () => {
    const queryCpmk = 'DELETE FROM cpmk WHERE id_cpmk = $1'
    const queryCpl = 'DELETE FROM cpl WHERE id_cpl = $1'
    const queryPl = 'DELETE FROM pl WHERE id_pl = $1'

    await pool.query(queryCpmk, [testCpmk.id_cpmk])
    await pool.query(queryCpl, [testCpl.id_cpl])
    await pool.query(queryPl, [testPl.id_pl])
  }

  beforeAll(async () => {
    await deleteDataInDB()
    await createTestParents()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  // ===========================================
  // POST /api/add/cpmk
  // ===========================================
  describe('POST /api/add/cpmk', () => {
    it('should create a new CPMK successfully (201)', async () => {
      const response = await request(app)
        .post('/api/add/cpmk')
        .send(testCpmk)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_cpmk).toBe(testCpmk.id_cpmk)
      expect(response.body.data.id_cpl).toBe(testCpl.id_cpl)
    })

    it('should fail with 409 if id_cpmk already exists', async () => {
      const response = await request(app)
        .post('/api/add/cpmk')
        .send(testCpmk)

      expect(response.statusCode).toBe(409)
      expect(response.body.message).toBe('CPMK with this ID already exists.')
    })

    it('should fail with 400 if a required field is missing (validation middleware)', async () => {
      const response = await request(app)
        .post('/api/add/cpmk')
        .send({ id_cpmk: 'CPMK-FAIL', id_cpl: testCpl.id_cpl }) // Missing deskripsi

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors[0].msg).toBe('deskripsi is required')
    })

    it('should fail with 404 if the parent CPL (id_cpl) does not exist', async () => {
      const response = await request(app)
        .post('/api/add/cpmk')
        .send({ ...testCpmk, id_cpmk: 'CPMK-BAD-PARENT', id_cpl: 'CPL-NONEXISTENT' })

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toContain('CPL with id CPL-NONEXISTENT not found.')
    })
  })

  // ===========================================
  // GET /api/list/cpmk & GET /api/list/cpmk?id_cpl
  // ===========================================
  describe('GET /api/list/cpmk', () => {
    it('should get all CPMKs', async () => {
      const response = await request(app).get('/api/list/cpmk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data.some(cpmk => cpmk.id_cpmk === testCpmk.id_cpmk)).toBe(true)
    })

    it('should get CPMKs filtered by parent CPL ID', async () => {
      const response = await request(app).get(`/api/list/cpmk?id_cpl=${testCpl.id_cpl}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBe(1)
      expect(response.body.data[0].id_cpmk).toBe(testCpmk.id_cpmk)
    })

    it('should return empty array for non-existent parent CPL ID', async () => {
      const response = await request(app).get('/api/list/cpmk?id_cpl=CPL-NONEXISTENT')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBe(0)
    })
  })

  // ===========================================
  // GET /api/view/cpmk/:id_cpmk
  // ===========================================
  describe('GET /api/view/cpmk/:id_cpmk', () => {
    it('should get a CPMK by id', async () => {
      const response = await request(app).get(`/api/view/cpmk/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_cpmk).toBe(testCpmk.id_cpmk)
    })

    it('should fail with 404 if CPMK not found', async () => {
      const response = await request(app).get('/api/view/cpmk/CPMK-NOTFOUND')

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('CPMK not found.')
    })
  })

  // ===========================================
  // PUT /api/update/cpmk/:id_cpmk
  // ===========================================
  describe('PUT /api/update/cpmk/:id_cpmk', () => {
    it('should update a CPMK successfully', async () => {
      const response = await request(app)
        .put(`/api/update/cpmk/${testCpmk.id_cpmk}`)
        .send(updatedCpmkData)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.deskripsi).toBe(updatedCpmkData.deskripsi)
    })

    it('should fail with 404 if CPMK to update is not found', async () => {
      const response = await request(app)
        .put('/api/update/cpmk/CPMK-NOTFOUND')
        .send(updatedCpmkData)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with 400 if required body data is missing (validation middleware)', async () => {
      const response = await request(app)
        .put(`/api/update/cpmk/${testCpmk.id_cpmk}`)
        .send({ id_cpl: testCpl.id_cpl }) // Missing deskripsi

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors[0].msg).toBe('deskripsi is required')
    })

    it('should fail with 404 if the new parent CPL (id_cpl) does not exist', async () => {
      const response = await request(app)
        .put(`/api/update/cpmk/${testCpmk.id_cpmk}`)
        .send({ deskripsi: 'New Desc', id_cpl: 'CPL-NONEXISTENT-2' })

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toContain('CPL with id CPL-NONEXISTENT-2 not found.')
    })
  })

  // ===========================================
  // DELETE /api/delete/cpmk/:id_cpmk
  // ===========================================
  describe('DELETE /api/delete/cpmk/:id_cpmk', () => {
    it('should delete a CPMK successfully', async () => {
      const response = await request(app).delete(`/api/delete/cpmk/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toBe('CPMK deleted successfully.')
    })

    it('should fail with 404 if CPMK to delete is not found', async () => {
      const response = await request(app).delete(`/api/delete/cpmk/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('CPMK not found.')
    })
  })

  // ===========================================
  // FINAL CLEANUP of Parent Data
  // ===========================================
  describe('Final Cleanup', () => {
    it('should clean up parent CPL and PL data', async () => {
      const cplResponse = await request(app).delete(`/api/delete/cpl/${testCpl.id_cpl}`)

      expect(cplResponse.statusCode).toBe(200)

      const plResponse = await request(app).delete(`/api/delete/pl/${testPl.id_pl}`)

      expect(plResponse.statusCode).toBe(200)
    })
  })
})
