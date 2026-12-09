const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('BK_MK API Endpoints', () => {
  // Define test data
  const testBk1 = { id_bk: 'BK-T1', nama: 'BK Test 1', deskripsi: 'Deskripsi 1' }
  const testBk2 = { id_bk: 'BK-T2', nama: 'BK Test 2', deskripsi: 'Deskripsi 2' }
  const testMk1 = { kode_mk: 'MK-T1', nama_mk: 'MK Test 1', deskripsi: 'Deskripsi 1' }
  const testMk2 = { kode_mk: 'MK-T2', nama_mk: 'MK Test 2', deskripsi: 'Deskripsi 2' }

  beforeAll(async () => {
    // Clean up database before all tests
    await pool.query('DELETE FROM bk_mk WHERE id_bk IN ($1, $2)', [testBk1.id_bk, testBk2.id_bk])
    await pool.query('DELETE FROM bk WHERE id_bk IN ($1, $2)', [testBk1.id_bk, testBk2.id_bk])
    await pool.query('DELETE FROM mk WHERE kode_mk IN ($1, $2)', [testMk1.kode_mk, testMk2.kode_mk])

    // Insert test data
    await request(app).post('/api/add/bk').send(testBk1)
    await request(app).post('/api/add/bk').send(testBk2)
    await request(app).post('/api/add/mata-kuliah').send(testMk1)
    await request(app).post('/api/add/mata-kuliah').send(testMk2)
  })

  afterAll(async () => {
    // Clean up database after all tests
    await pool.query('DELETE FROM bk_mk WHERE id_bk IN ($1, $2)', [testBk1.id_bk, testBk2.id_bk])
    await pool.query('DELETE FROM bk WHERE id_bk IN ($1, $2)', [testBk1.id_bk, testBk2.id_bk])
    await pool.query('DELETE FROM mk WHERE kode_mk IN ($1, $2)', [testMk1.kode_mk, testMk2.kode_mk])
    pool.end()
  })

  // Test case for creating a new BK-MK association
  describe('POST /api/add/bk-mk', () => {
    it('should create a new BK-MK association', async () => {
      const response = await request(app)
        .post('/api/add/bk-mk')
        .send({ id_bk: testBk1.id_bk, id_mk: testMk1.kode_mk })

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data).toHaveProperty('id_bk', testBk1.id_bk)
      expect(response.body.data).toHaveProperty('id_mk', testMk1.kode_mk)
    })
  })

  // Test case for getting all BK-MK associations
  describe('GET /api/list/bk-mk', () => {
    it('should get all BK-MK associations', async () => {
      const response = await request(app).get('/api/list/bk-mk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })
  })

  // Test case for updating a BK-MK association
  describe('PUT /api/update/bk-mk/:id_bk_lama/:id_mk_lama', () => {
    it('should update a BK-MK association', async () => {
      const response = await request(app)
        .put(`/api/update/bk-mk/${testBk1.id_bk}/${testMk1.kode_mk}`)
        .send({ id_bk_baru: testBk2.id_bk, id_mk_baru: testMk2.kode_mk })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data).toHaveProperty('id_bk', testBk2.id_bk)
      expect(response.body.data).toHaveProperty('id_mk', testMk2.kode_mk)
    })
  })

  // Test case for deleting a BK-MK association
  describe('DELETE /api/delete/bk-mk/:id_bk/:id_mk', () => {
    it('should delete a BK-MK association', async () => {
      // We test deleting the updated association
      const response = await request(app).delete(`/api/delete/bk-mk/${testBk2.id_bk}/${testMk2.kode_mk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })
  })
})
