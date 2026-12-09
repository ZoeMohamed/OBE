const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('PL API Endpoints', () => {

  const deleteDataInDB = async () => {
    const query = 'DELETE FROM pl WHERE id_pl = $1'

    await pool.query(query, [testPl.id_pl])
  }

  beforeAll(async () => {
    await deleteDataInDB()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  const testPl = {
    id_pl: 'PL-TEST',
    deskripsi: 'Test PL',
  }

  const updatedTestPl = {
    deskripsi: 'Updated Test PL',
  }

  describe('POST /api/add/pl', () => {
    it('should create a new PL', async () => {
      const response = await request(app)
        .post('/api/add/pl')
        .send(testPl)

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_pl).toBe(testPl.id_pl)
    })

    it('should fail if id_pl already exists', async () => {
      const response = await request(app)
        .post('/api/add/pl')
        .send(testPl)

      expect(response.statusCode).toBe(409)
    })

    it('should fail with missing id_pl', async () => {
      const response = await request(app)
        .post('/api/add/pl')
        .send({ deskripsi: 'Missing id_pl' })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing deskripsi', async () => {
      const response = await request(app)
        .post('/api/add/pl')
        .send({ id_pl: 'PL-FAIL' })

      expect(response.statusCode).toBe(400)
    })
  })

  describe('GET /api/list/pl', () => {
    it('should get all PL', async () => {
      const response = await request(app).get('/api/list/pl')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })
  })

  describe('GET /api/view/pl/:id_pl', () => {
    it('should get a PL by id', async () => {
      const response = await request(app).get(`/api/view/pl/${testPl.id_pl}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_pl).toBe(testPl.id_pl)
    })

    it('should fail if PL not found', async () => {
      const response = await request(app).get('/api/view/pl/PL-NOTFO')

      expect(response.statusCode).toBe(404)
    })
  })

  describe('PUT /api/update/pl/:id_pl', () => {
    it('should update a PL', async () => {
      const response = await request(app)
        .put(`/api/update/pl/${testPl.id_pl}`)
        .send(updatedTestPl)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.deskripsi).toBe(updatedTestPl.deskripsi)
    })

    it('should fail if PL not found', async () => {
      const response = await request(app)
        .put('/api/update/pl/PL-NOTFO')
        .send(updatedTestPl)

      expect(response.statusCode).toBe(404)
    })

    it('should fail with missing deskripsi', async () => {
      const response = await request(app)
        .put(`/api/update/pl/${testPl.id_pl}`)
        .send({})

      expect(response.statusCode).toBe(400)
    })
  })

  describe('DELETE /api/delete/pl/:id_pl', () => {
    it('should delete a PL', async () => {
      const response = await request(app).delete(`/api/delete/pl/${testPl.id_pl}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should fail if PL not found', async () => {
      const response = await request(app).delete('/api/delete/pl/PL-NOTFO')

      expect(response.statusCode).toBe(404)
    })
  })
})
