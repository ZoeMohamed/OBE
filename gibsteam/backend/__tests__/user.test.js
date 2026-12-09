const request = require('supertest')
const app = require('../server')

describe('User API Endpoints', () => {

  const testUser = {
    nip: '111111111111111111',
    password: '111111111111111111',
  }

  const testMahasiswa = {
    nim: '24060120120002',
    password: '24060120120002',
  }

  describe('POST /api/login/dosen', () => {
    it('should login successfully with correct credentials', async () => {
      const response = await request(app)
        .post('/api/login/dosen')
        .send({
          nip: testUser.nip,
          password: testUser.password,
        })

      expect(response.statusCode).toBe(200)
      expect(response.body).toHaveProperty('token')
      expect(response.body.user.nip).toBe(testUser.nip)
      expect(response.body.user).toHaveProperty('role')
    })

    it('should fail with incorrect password', async () => {
      const response = await request(app)
        .post('/api/login/dosen')
        .send({
          nip: testUser.nip,
          password: 'wrongpassword',
        })

      expect(response.statusCode).toBe(401)
    })

    it('should fail if user not found', async () => {
      const response = await request(app)
        .post('/api/login/dosen')
        .send({
          nip: '000000000000000000',
          password: 'password123',
        })

      expect(response.statusCode).toBe(404)
    })
  })

  describe('POST /api/login/mahasiswa', () => {
    it('should login successfully with correct credentials', async () => {
      const response = await request(app)
        .post('/api/login/mahasiswa')
        .send({
          nim: testMahasiswa.nim,
          password: testMahasiswa.nim,
        })

      expect(response.statusCode).toBe(200)
      expect(response.body).toHaveProperty('token')
      expect(response.body.user.nim).toBe(testMahasiswa.nim)
      expect(response.body.user.role).toBe('Mahasiswa')
    })

    // it('should fail with incorrect password', async () => {
    //   const response = await request(app)
    //     .post('/api/login/mahasiswa')
    //     .send({
    //       nim: testMahasiswa.nim,
    //       password: 'wrongpassword',
    //     })
    //
    //   expect(response.statusCode).toBe(401)
    // })

    it('should fail if user not found', async () => {
      const response = await request(app)
        .post('/api/login/mahasiswa')
        .send({
          nim: '44060120111111',
          password: '00000000000000',
        })

      expect(response.statusCode).toBe(404)
    })
  })
})
