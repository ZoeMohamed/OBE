const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('CPL SNDIKTI API Endpoints', () => {
  const testPl = { id_pl: 'PL-SNI', deskripsi: 'Parent PL for CPL SNDIKTI Testing' }
  const testCpl = { id_cpl: 'CPL-KTI', deskripsi: 'Parent CPL for CPL SNDIKTI Testing', id_pl: testPl.id_pl }

  const testCplSndikti = {
    id_sn: 'SN1',
    aspek: 'SIKAP',
    deskripsi: 'Test Deskripsi CPL SNDIKTI',
    id_cpl: testCpl.id_cpl,
  }
  const updatedCplSndiktiData = {
    aspek: 'PENGETAHUAN',
    deskripsi: 'Updated Deskripsi CPL SNDIKTI',
    id_cpl: testCpl.id_cpl,
  }

  const createTestParents = async () => {
    await request(app).post('/api/add/pl').send(testPl)
    await request(app).post('/api/add/cpl').send(testCpl)
  }

  const deleteDataInDB = async () => {
    await pool.query('DELETE FROM cpl_sndikti WHERE id_sn = $1', [testCplSndikti.id_sn])
    await pool.query('DELETE FROM cpl WHERE id_cpl = $1', [testCpl.id_cpl])
    await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])
  }

  beforeAll(async () => {
    await deleteDataInDB()
    await createTestParents()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  describe('POST /api/add/cpl-sndikti', () => {
    it('should create a new CPL SNDIKTI successfully', async () => {
      const response = await request(app)
        .post('/api/add/cpl-sndikti')
        .send(testCplSndikti)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_sn).toBe(testCplSndikti.id_sn)
    })

    it('should fail if id_sn already exists', async () => {
      const response = await request(app)
        .post('/api/add/cpl-sndikti')
        .send(testCplSndikti)

      expect(response.statusCode).toBe(409)
    })
  })

  describe('GET /api/list/cpl-sndikti', () => {
    it('should get all CPL SNDIKTI', async () => {
      const response = await request(app).get('/api/list/cpl-sndikti')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })
  })

  describe('GET /api/view/cpl-sndikti/:id_sn', () => {
    it('should get a CPL SNDIKTI by id', async () => {
      const response = await request(app).get(`/api/view/cpl-sndikti/${testCplSndikti.id_sn}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_sn).toBe(testCplSndikti.id_sn)
    })
  })

  describe('PUT /api/update/cpl-sndikti/:id_sn', () => {
    it('should update a CPL SNDIKTI successfully', async () => {
      const response = await request(app)
        .put(`/api/update/cpl-sndikti/${testCplSndikti.id_sn}`)
        .send(updatedCplSndiktiData)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.aspek).toBe(updatedCplSndiktiData.aspek)
    })
  })

  describe('DELETE /api/delete/cpl-sndikti/:id_sn', () => {
    it('should delete a CPL SNDIKTI successfully', async () => {
      const response = await request(app).delete(`/api/delete/cpl-sndikti/${testCplSndikti.id_sn}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })
  })
})
