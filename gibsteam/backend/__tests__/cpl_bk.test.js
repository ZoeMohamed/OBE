const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('CPL_BK API Endpoints', () => {
  const testPl = { id_pl: 'PL-CB', deskripsi: 'Test PL for CPL-BK' }
  const testCpl1 = { id_cpl: 'CPL-CB1', deskripsi: 'Test CPL 1 for CPL-BK', id_pl: testPl.id_pl }
  const testCpl2 = { id_cpl: 'CPL-CB2', deskripsi: 'Test CPL 2 for CPL-BK', id_pl: testPl.id_pl }
  const testBk1 = { id_bk: 'CB-1', nama: 'Test BK 1 for CPL-BK' }
  const testBk2 = { id_bk: 'CB-2', nama: 'Test BK 2 for CPL-BK' }

  beforeAll(async () => {
    await pool.query('DELETE FROM cpl_bk WHERE id_cpl IN ($1, $2)', [testCpl1.id_cpl, testCpl2.id_cpl])
    await pool.query('DELETE FROM cpl WHERE id_cpl IN ($1, $2)', [testCpl1.id_cpl, testCpl2.id_cpl])
    await pool.query('DELETE FROM bk WHERE id_bk IN ($1, $2)', [testBk1.id_bk, testBk2.id_bk])
    await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])

    await request(app).post('/api/add/pl').send(testPl)
    await request(app).post('/api/add/cpl').send(testCpl1)
    await request(app).post('/api/add/cpl').send(testCpl2)
    await request(app).post('/api/add/bk').send(testBk1)
    await request(app).post('/api/add/bk').send(testBk2)
  })

  afterAll(async () => {
    await pool.query('DELETE FROM cpl_bk WHERE id_cpl IN ($1, $2)', [testCpl1.id_cpl, testCpl2.id_cpl])
    await pool.query('DELETE FROM cpl WHERE id_cpl IN ($1, $2)', [testCpl1.id_cpl, testCpl2.id_cpl])
    await pool.query('DELETE FROM bk WHERE id_bk IN ($1, $2)', [testBk1.id_bk, testBk2.id_bk])
    await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])
    await pool.end()
  })

  describe('POST /api/add/cpl-bk', () => {
    it('should create a new CPL-BK association', async () => {
      const response = await request(app)
        .post('/api/add/cpl-bk')
        .send({ id_cpl: testCpl1.id_cpl, id_bk: testBk1.id_bk })

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data).toHaveProperty('id_cpl', testCpl1.id_cpl)
      expect(response.body.data).toHaveProperty('id_bk', testBk1.id_bk)
    })

    it('should fail if the association already exists', async () => {
      const response = await request(app)
        .post('/api/add/cpl-bk')
        .send({ id_cpl: testCpl1.id_cpl, id_bk: testBk1.id_bk })

      expect(response.statusCode).toBe(409)
    })

    it('should fail with missing id_cpl', async () => {
      const response = await request(app)
        .post('/api/add/cpl-bk')
        .send({ id_bk: testBk1.id_bk })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing id_bk', async () => {
      const response = await request(app)
        .post('/api/add/cpl-bk')
        .send({ id_cpl: testCpl1.id_cpl })

      expect(response.statusCode).toBe(400)
    })
  })

  describe('GET /api/list/cpl-bk', () => {
    it('should get all CPL-BK associations', async () => {
      const response = await request(app).get('/api/list/cpl-bk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })

    it('should filter by id_cpl', async () => {
      const response = await request(app).get(`/api/list/cpl-bk?id_cpl=${testCpl1.id_cpl}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.every((item) => item.id_cpl === testCpl1.id_cpl)).toBe(true)
    })

    it('should filter by id_bk', async () => {
      const response = await request(app).get(`/api/list/cpl-bk?id_bk=${testBk1.id_bk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.every((item) => item.id_bk === testBk1.id_bk)).toBe(true)
    })
  })

  describe('PUT /api/update/cpl-bk/:id_cpl_lama/:id_bk_lama', () => {
    it('should update a CPL-BK association', async () => {
      const response = await request(app)
        .put(`/api/update/cpl-bk/${testCpl1.id_cpl}/${testBk1.id_bk}`)
        .send({ id_cpl_baru: testCpl2.id_cpl, id_bk_baru: testBk2.id_bk })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data).toHaveProperty('id_cpl', testCpl2.id_cpl)
      expect(response.body.data).toHaveProperty('id_bk', testBk2.id_bk)
    })

    it('should fail if old association does not exist', async () => {
      const response = await request(app)
        .put('/api/update/cpl-bk/NONEXISTENT/NONEXISTENT')
        .send({ id_cpl_baru: testCpl1.id_cpl, id_bk_baru: testBk1.id_bk })

      expect(response.statusCode).toBe(404)
    })

    it('should fail if new CPL does not exist', async () => {
      const response = await request(app)
        .put(`/api/update/cpl-bk/${testCpl2.id_cpl}/${testBk2.id_bk}`)
        .send({ id_cpl_baru: 'NONEXISTENT', id_bk_baru: testBk1.id_bk })

      expect(response.statusCode).toBe(404)
    })

    it('should fail if new BK does not exist', async () => {
      const response = await request(app)
        .put(`/api/update/cpl-bk/${testCpl2.id_cpl}/${testBk2.id_bk}`)
        .send({ id_cpl_baru: testCpl1.id_cpl, id_bk_baru: 'NONEXISTENT' })

      expect(response.statusCode).toBe(404)
    })

    it('should fail with missing id_cpl_baru', async () => {
      const response = await request(app)
        .put(`/api/update/cpl-bk/${testCpl2.id_cpl}/${testBk2.id_bk}`)
        .send({ id_bk_baru: testBk1.id_bk })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing id_bk_baru', async () => {
      const response = await request(app)
        .put(`/api/update/cpl-bk/${testCpl2.id_cpl}/${testBk2.id_bk}`)
        .send({ id_cpl_baru: testCpl1.id_cpl })

      expect(response.statusCode).toBe(400)
    })

    it('should fail if new association already exists', async () => {
      // Create a second association to conflict with
      await request(app)
        .post('/api/add/cpl-bk')
        .send({ id_cpl: testCpl1.id_cpl, id_bk: testBk1.id_bk })

      const response = await request(app)
        .put(`/api/update/cpl-bk/${testCpl2.id_cpl}/${testBk2.id_bk}`)
        .send({ id_cpl_baru: testCpl1.id_cpl, id_bk_baru: testBk1.id_bk })

      expect(response.statusCode).toBe(409)
    })
  })

  describe('DELETE /api/delete/cpl-bk/:id_cpl/:id_bk', () => {
    it('should delete a CPL-BK association', async () => {
      const response = await request(app).delete(`/api/delete/cpl-bk/${testCpl2.id_cpl}/${testBk2.id_bk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should delete the second CPL-BK association', async () => {
      const response = await request(app).delete(`/api/delete/cpl-bk/${testCpl1.id_cpl}/${testBk1.id_bk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    it('should fail if the association does not exist', async () => {
      const response = await request(app).delete(`/api/delete/cpl-bk/${testCpl1.id_cpl}/${testBk1.id_bk}`)

      expect(response.statusCode).toBe(404)
    })
  })
})
