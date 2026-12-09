const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('Periode API Endpoints', () => {
  const testPeriode = {
    id_periode: '24251',
  }

  const updatedPeriodeData = {
    id_periode: '24252',
  }

  const deleteDataInDB = async () => {
    await pool.query('DELETE FROM periode WHERE id_periode = $1', [testPeriode.id_periode])
    await pool.query('DELETE FROM periode WHERE id_periode = $1', [updatedPeriodeData.id_periode])
  }

  beforeAll(async () => {
    await deleteDataInDB()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  // ===========================================
  // POST /api/add/periode
  // ===========================================
  describe('POST /api/add/periode', () => {
    it('should create a new Periode successfully (201)', async () => {
      const response = await request(app)
        .post('/api/add/periode')
        .send(testPeriode)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_periode).toBe(testPeriode.id_periode)
      expect(response.body.message).toBe('Periode created successfully.')
    })

    it('should fail with 409 if id_periode already exists', async () => {
      const response = await request(app)
        .post('/api/add/periode')
        .send(testPeriode)

      expect(response.statusCode).toBe(409)
      expect(response.body.message).toBe('Periode with this ID already exists.')
    })

    it('should fail with 400 if id_periode is missing', async () => {
      const response = await request(app)
        .post('/api/add/periode')
        .send({})

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
      expect(response.body.errors.some(err => err === 'Periode ID is required.')).toBe(true)
    })

    it('should fail with 400 if id_periode is not 5 characters', async () => {
      const response = await request(app)
        .post('/api/add/periode')
        .send({ id_periode: '123' })

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
    })
  })

  // ===========================================
  // GET /api/list/periode
  // ===========================================
  describe('GET /api/list/periode', () => {
    it('should get all Periode (200)', async () => {
      const response = await request(app).get('/api/list/periode')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.some(p => p.id_periode === testPeriode.id_periode)).toBe(true)
    })
  })

  // ===========================================
  // GET /api/view/periode/:id_periode
  // ===========================================
  describe('GET /api/view/periode/:id_periode', () => {
    it('should get a Periode by ID (200)', async () => {
      const response = await request(app).get(`/api/view/periode/${testPeriode.id_periode}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_periode).toBe(testPeriode.id_periode)
    })

    it('should fail with 404 if Periode not found', async () => {
      const response = await request(app).get('/api/view/periode/99999')

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('Periode not found.')
    })
  })

  // ===========================================
  // PUT /api/update/periode/:id_periode
  // ===========================================
  describe('PUT /api/update/periode/:id_periode', () => {
    it('should update a Periode successfully (200)', async () => {
      const response = await request(app)
        .put(`/api/update/periode/${testPeriode.id_periode}`)
        .send(updatedPeriodeData)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_periode).toBe(updatedPeriodeData.id_periode)
      expect(response.body.message).toBe('Periode updated successfully.')
    })

    it('should fail with 404 if Periode to update is not found', async () => {
      const response = await request(app)
        .put('/api/update/periode/99999')
        .send({ id_periode: '88888' })

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('Periode not found.')
    })

    it('should fail with 400 if required body data is missing', async () => {
      const response = await request(app)
        .put(`/api/update/periode/${updatedPeriodeData.id_periode}`)
        .send({})

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
    })

    it('should fail with 400 if new id_periode is not 5 characters', async () => {
      const response = await request(app)
        .put(`/api/update/periode/${updatedPeriodeData.id_periode}`)
        .send({ id_periode: '123' })

      expect(response.statusCode).toBe(400)
      expect(response.body.errors).toBeDefined()
    })
  })

  // ===========================================
  // DELETE /api/delete/periode/:id_periode
  // ===========================================
  describe('DELETE /api/delete/periode/:id_periode', () => {
    it('should delete a Periode successfully (200)', async () => {
      const response = await request(app).delete(`/api/delete/periode/${updatedPeriodeData.id_periode}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.message).toBe('Periode deleted successfully.')
    })

    it('should fail with 404 if Periode to delete is not found', async () => {
      const response = await request(app).delete(`/api/delete/periode/${updatedPeriodeData.id_periode}`)

      expect(response.statusCode).toBe(404)
      expect(response.body.message).toBe('Periode not found.')
    })
  })
})
