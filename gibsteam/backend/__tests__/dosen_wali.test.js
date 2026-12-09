const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('Dosen Wali API Endpoints', () => {
  const testDosen = {
    nip: '199999999999999999',
    nama: 'Dosen Wali Test',
    password: 'testpassword123',
    role: 'Dosen',
  }

  const testMahasiswa1 = {
    nim: '24060199990001',
    nama: 'Mahasiswa Test 1',
  }

  const testMahasiswa2 = {
    nim: '24060199990002',
    nama: 'Mahasiswa Test 2',
  }

  const deleteDataInDB = async () => {
    try {
      // Delete in correct order (child -> parent)
      await pool.query('DELETE FROM dosen_wali WHERE nip = $1', [testDosen.nip])
      await pool.query('DELETE FROM mahasiswa WHERE nim = $1', [testMahasiswa1.nim])
      await pool.query('DELETE FROM mahasiswa WHERE nim = $1', [testMahasiswa2.nim])
      await pool.query('DELETE FROM dosen WHERE nip = $1', [testDosen.nip])
    } catch (error) {
      console.log('Cleanup error (ignored):', error.message)
    }
  }

  const createTestData = async () => {
    // Create test dosen
    await pool.query(
      'INSERT INTO dosen (nip, nama, password, role) VALUES ($1, $2, $3, $4)',
      [testDosen.nip, testDosen.nama, testDosen.password, testDosen.role],
    )

    // Create test mahasiswa
    await pool.query(
      'INSERT INTO mahasiswa (nim, nama) VALUES ($1, $2)',
      [testMahasiswa1.nim, testMahasiswa1.nama],
    )
    await pool.query(
      'INSERT INTO mahasiswa (nim, nama) VALUES ($1, $2)',
      [testMahasiswa2.nim, testMahasiswa2.nama],
    )

    // Create dosen_wali relationships
    await pool.query(
      'INSERT INTO dosen_wali (nip, nim) VALUES ($1, $2)',
      [testDosen.nip, testMahasiswa1.nim],
    )
    await pool.query(
      'INSERT INTO dosen_wali (nip, nim) VALUES ($1, $2)',
      [testDosen.nip, testMahasiswa2.nim],
    )
  }

  beforeAll(async () => {
    await deleteDataInDB()
    await createTestData()
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  describe('GET /api/list/dosen-wali', () => {
    it('should get all dosen wali', async () => {
      const response = await request(app).get('/api/list/dosen-wali')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
    })

    it('should contain test dosen wali data', async () => {
      const response = await request(app).get('/api/list/dosen-wali')

      expect(response.statusCode).toBe(200)

      const testData = response.body.data.filter((item) => item.nip === testDosen.nip)

      expect(testData.length).toBe(2)
    })
  })

  describe('GET /api/view/dosen-wali/:nip', () => {
    it('should get dosen wali by nip', async () => {
      const response = await request(app).get(`/api/view/dosen-wali/${testDosen.nip}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data).toBeDefined()
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.length).toBe(2)
    })

    it('should return all mahasiswa under dosen wali', async () => {
      const response = await request(app).get(`/api/view/dosen-wali/${testDosen.nip}`)

      expect(response.statusCode).toBe(200)

      const nimList = response.body.data.map((item) => item.nim)

      expect(nimList).toContain(testMahasiswa1.nim)
      expect(nimList).toContain(testMahasiswa2.nim)
    })

    it('should return empty array for non-existent nip', async () => {
      const response = await request(app).get('/api/view/dosen-wali/000000000000000000')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.length).toBe(0)
    })
  })
})
