const request = require('supertest')
const app = require('../server')
const pool = require('../config/database')

describe('CPMK_MK API Endpoints', () => {
  const testPl = { id_pl: 'PL-CPMK', deskripsi: 'Test PL' }
  const testCpl = { id_cpl: 'CPL-C', deskripsi: 'Test CPL', id_pl: testPl.id_pl }
  const testCpmk = { id_cpmk: 'CPMK', deskripsi: 'Test CPMK', id_cpl: testCpl.id_cpl }
  const testMk = { kode_mk: 'MK-C', nama_mk: 'Test MK', deskripsi: 'Deskripsi' }

  beforeAll(async () => {
    await pool.query('DELETE FROM cpmk_mk WHERE id_cpmk = $1', [testCpmk.id_cpmk])
    await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk.id_cpmk])
    await pool.query('DELETE FROM cpl WHERE id_cpl = $1', [testCpl.id_cpl])
    await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])
    await pool.query('DELETE FROM mk WHERE kode_mk = $1', [testMk.kode_mk])

    await request(app).post('/api/add/pl').send(testPl)
    await request(app).post('/api/add/cpl').send(testCpl)
    await request(app).post('/api/add/cpmk').send(testCpmk)
    await request(app).post('/api/add/mata-kuliah').send(testMk)
  })

  afterAll(async () => {
    await pool.query('DELETE FROM cpmk_mk WHERE id_cpmk = $1', [testCpmk.id_cpmk])
    await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk.id_cpmk])
    await pool.query('DELETE FROM cpl WHERE id_cpl = $1', [testCpl.id_cpl])
    await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])
    await pool.query('DELETE FROM mk WHERE kode_mk = $1', [testMk.kode_mk])
    await pool.end()
  })

  describe('POST /api/add/cpmk-mk', () => {
    it('should create a new CPMK-MK association', async () => {
      const response = await request(app)
        .post('/api/add/cpmk-mk')
        .send({ id_cpmk: testCpmk.id_cpmk, id_mk: testMk.kode_mk })

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
    })
  })

  describe('GET /api/list/cpmk-mk', () => {
    it('should get all CPMK-MK associations', async () => {
      const response = await request(app).get('/api/list/cpmk-mk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })
  })

  describe('DELETE /api/delete/cpmk-mk/:id_cpmk/:id_mk', () => {
    it('should delete a CPMK-MK association', async () => {
      const response = await request(app).delete(`/api/delete/cpmk-mk/${testCpmk.id_cpmk}/${testMk.kode_mk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })
  })
})
