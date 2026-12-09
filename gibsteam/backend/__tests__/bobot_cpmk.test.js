const request = require('supertest')
const app = require('../server')
const pool = require('../utils/config/database')

describe('BOBOT_CPMK API Endpoints', () => {
  const testPl = {
    id_pl: 'PL-BC',
    deskripsi: 'PL Bobot Test',
  }

  const testCpl = {
    id_cpl: 'CPL-BC',
    deskripsi: 'CPL Bobot Test',
    id_pl: 'PL-BC',
  }

  const testCpmk = {
    id_cpmk: 'CPMK-BC',
    deskripsi: 'CPMK Bobot Test',
    id_cpl: 'CPL-BC',
  }

  const testKurikulum = {
    id_kurikulum: 'KUR-BC',
    nama_kurikulum: 'Kurikulum Bobot Test',
    tahun_mulai: 2024,
    jumlah_sks_minimal: 144,
  }

  const testMk = {
    kode_mk: 'MKBC001',
    nama_mk: 'MK Bobot Test',
    deskripsi: 'Deskripsi MK Bobot Test',
  }

  const testPeriode = {
    id_periode: '20247',
  }

  const testMkPeriode = {
    id_kurikulum: 'KUR-BC',
    kode_mk: 'MKBC001',
    id_periode: '20247',
    sks: 3,
    jenis_mk: 'Wajib',
  }

  const testBobotCpmk = {
    bobot_persen: 25.5,
  }

  const updatedBobotCpmk = {
    bobot_persen: 30.0,
  }

  let createdMkPeriodeId

  const deleteDataInDB = async () => {
    try {
      await pool.query('DELETE FROM bobot_cpmk WHERE id_cpmk = $1', [testCpmk.id_cpmk])

      const mkPeriodeResult = await pool.query(
        'SELECT id_mk_periode FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode],
      )

      if (mkPeriodeResult.rows.length > 0) {
        const mkPeriodeId = mkPeriodeResult.rows[0].id_mk_periode

        await pool.query('DELETE FROM bobot_cpmk WHERE id_mk_periode = $1', [mkPeriodeId])
      }

      // Step 3: Delete mk_periode
      await pool.query(
        'DELETE FROM mk_periode WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3',
        [testKurikulum.id_kurikulum, testMk.kode_mk, testPeriode.id_periode],
      )

      // Step 4: Delete cpmk (has FK to cpl)
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk.id_cpmk])

      // Step 5: Delete cpl (has FK to pl)
      await pool.query('DELETE FROM cpl WHERE id_cpl = $1', [testCpl.id_cpl])

      // Step 6: Delete pl
      await pool.query('DELETE FROM pl WHERE id_pl = $1', [testPl.id_pl])

      // Step 7: Delete other test entities
      await pool.query('DELETE FROM kurikulum WHERE id_kurikulum = $1', [testKurikulum.id_kurikulum])
      await pool.query('DELETE FROM mk WHERE kode_mk = $1', [testMk.kode_mk])
      await pool.query('DELETE FROM periode WHERE id_periode = $1', [testPeriode.id_periode])
    } catch (error) {
      // Ignore errors during cleanup (data might not exist yet)
      console.log('Cleanup error (ignored):', error.message)
    }
  }

  beforeAll(async () => {
    await deleteDataInDB()

    // Create dependencies
    await request(app).post('/api/add/pl').send(testPl)
    await request(app).post('/api/add/cpl').send(testCpl)
    await request(app).post('/api/add/cpmk').send(testCpmk)
    await request(app).post('/api/add/kurikulum').send(testKurikulum)
    await request(app).post('/api/add/mata-kuliah').send(testMk)
    await request(app).post('/api/add/periode').send(testPeriode)

    const mkPeriodeRes = await request(app).post('/api/add/mk-periode').send(testMkPeriode)

    createdMkPeriodeId = mkPeriodeRes.body.data.id_mk_periode
  })

  afterAll(async () => {
    await deleteDataInDB()
    await pool.end()
  })

  describe('POST /api/add/bobot-cpmk', () => {
    it('should create a new Bobot CPMK', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          ...testBobotCpmk,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
        })

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_mk_periode).toBe(createdMkPeriodeId)
      expect(response.body.data.id_cpmk).toBe(testCpmk.id_cpmk)
      expect(parseFloat(response.body.data.bobot_persen)).toBe(testBobotCpmk.bobot_persen)
    })

    it('should fail if combination already exists', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          ...testBobotCpmk,
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
        })

      expect(response.statusCode).toBe(409)
    })

    it('should fail with missing id_mk_periode', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_cpmk: testCpmk.id_cpmk,
          bobot_persen: 25,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing id_cpmk', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_mk_periode: createdMkPeriodeId,
          bobot_persen: 25,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with missing bobot_persen', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk.id_cpmk,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with bobot_persen < 0', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_mk_periode: 999,
          id_cpmk: 'CPMK-XX',
          bobot_persen: -5,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with bobot_persen > 100', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_mk_periode: 999,
          id_cpmk: 'CPMK-XX',
          bobot_persen: 105,
        })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with non-numeric bobot_persen', async () => {
      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_mk_periode: 999,
          id_cpmk: 'CPMK-XX',
          bobot_persen: 'abc',
        })

      expect(response.statusCode).toBe(400)
    })

    // it('should fail if cpmk not found', async () => {
    //   const response = await request(app)
    //     .post('/api/add/bobot-cpmk')
    //     .send({
    //       id_mk_periode: createdMkPeriodeId,
    //       id_cpmk: 'CPMK-NOT',
    //       bobot_persen: 25,
    //     })
    //
    //   expect(response.statusCode).toBe(404)
    // })

    it('should accept bobot_persen = 0', async () => {
      // Create another cpmk for this test
      const testCpmk2 = {
        id_cpmk: 'CPMK-BC2',
        deskripsi: 'CPMK Bobot Test 2',
        id_cpl: testCpl.id_cpl,
      }

      await request(app).post('/api/add/cpmk').send(testCpmk2)

      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk2.id_cpmk,
          bobot_persen: 0,
        })

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(parseFloat(response.body.data.bobot_persen)).toBe(0)

      // Cleanup
      await pool.query('DELETE FROM bobot_cpmk WHERE id_cpmk = $1', [testCpmk2.id_cpmk])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk2.id_cpmk])
    })

    it('should accept bobot_persen = 100', async () => {
      // Create another cpmk for this test
      const testCpmk3 = {
        id_cpmk: 'CPMK-BC3',
        deskripsi: 'CPMK Bobot Test 3',
        id_cpl: testCpl.id_cpl,
      }

      await request(app).post('/api/add/cpmk').send(testCpmk3)

      const response = await request(app)
        .post('/api/add/bobot-cpmk')
        .send({
          id_mk_periode: createdMkPeriodeId,
          id_cpmk: testCpmk3.id_cpmk,
          bobot_persen: 100,
        })

      expect(response.statusCode).toBe(201)
      expect(response.body.success).toBe(true)
      expect(parseFloat(response.body.data.bobot_persen)).toBe(100)

      // Cleanup
      await pool.query('DELETE FROM bobot_cpmk WHERE id_cpmk = $1', [testCpmk3.id_cpmk])
      await pool.query('DELETE FROM cpmk WHERE id_cpmk = $1', [testCpmk3.id_cpmk])
    })
  })

  describe('GET /api/list/bobot-cpmk', () => {
    it('should get all Bobot CPMK', async () => {
      const response = await request(app).get('/api/list/bobot-cpmk')

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(Array.isArray(response.body.data)).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
    })

    it('should filter by id_mk_periode', async () => {
      const response = await request(app)
        .get('/api/list/bobot-cpmk')
        .query({ id_mk_periode: createdMkPeriodeId })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_mk_periode).toBe(createdMkPeriodeId)
    })

    it('should filter by id_cpmk', async () => {
      const response = await request(app)
        .get('/api/list/bobot-cpmk')
        .query({ id_cpmk: testCpmk.id_cpmk })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBeGreaterThanOrEqual(1)
      expect(response.body.data[0].id_cpmk).toBe(testCpmk.id_cpmk)
    })

    it('should return empty array if no data matches filter', async () => {
      const response = await request(app)
        .get('/api/list/bobot-cpmk')
        .query({ id_cpmk: 'CPMK-NOTEXIST' })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.length).toBe(0)
    })
  })

  describe('GET /api/view/bobot-cpmk/:id_mk_periode/:id_cpmk', () => {
    it('should get a Bobot CPMK by id', async () => {
      const response = await request(app)
        .get(`/api/view/bobot-cpmk/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(response.body.data.id_mk_periode).toBe(createdMkPeriodeId)
      expect(response.body.data.id_cpmk).toBe(testCpmk.id_cpmk)
    })

    // it('should fail if Bobot CPMK not found', async () => {
    //   const response = await request(app)
    //     .get('/api/view/bobot-cpmk/999/CPMK-NOTFOUND')
    //
    //   expect(response.statusCode).toBe(404)
    // })
    //
    it('should fail with invalid id_mk_periode format', async () => {
      const response = await request(app)
        .get(`/api/view/bobot-cpmk/invalid/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(400)
    })
  })

  describe('PUT /api/update/bobot-cpmk/:id_mk_periode/:id_cpmk', () => {
    it('should update a Bobot CPMK', async () => {
      const response = await request(app)
        .put(`/api/update/bobot-cpmk/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send(updatedBobotCpmk)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(parseFloat(response.body.data.bobot_persen)).toBe(updatedBobotCpmk.bobot_persen)
    })

    // it('should fail if Bobot CPMK not found', async () => {
    //   const response = await request(app)
    //     .put('/api/update/bobot-cpmk/999999/CPMK-NOTFOUND')
    //     .send(updatedBobotCpmk)
    //
    //   expect(response.statusCode).toBe(404)
    // })

    it('should fail with missing bobot_persen', async () => {
      const response = await request(app)
        .put(`/api/update/bobot-cpmk/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send({})

      expect(response.statusCode).toBe(400)
    })

    it('should fail with bobot_persen < 0', async () => {
      const response = await request(app)
        .put(`/api/update/bobot-cpmk/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send({ bobot_persen: -10 })

      expect(response.statusCode).toBe(400)
    })

    it('should fail with bobot_persen > 100', async () => {
      const response = await request(app)
        .put(`/api/update/bobot-cpmk/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send({ bobot_persen: 110 })

      expect(response.statusCode).toBe(400)
    })

    it('should update with decimal bobot_persen', async () => {
      const response = await request(app)
        .put(`/api/update/bobot-cpmk/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)
        .send({ bobot_persen: 27.75 })

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
      expect(parseFloat(response.body.data.bobot_persen)).toBe(27.75)
    })
  })

  describe('DELETE /api/delete/bobot-cpmk/:id_mk_periode/:id_cpmk', () => {
    it('should delete a Bobot CPMK', async () => {
      const response = await request(app)
        .delete(`/api/delete/bobot-cpmk/${createdMkPeriodeId}/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(200)
      expect(response.body.success).toBe(true)
    })

    // it('should fail if Bobot CPMK not found', async () => {
    //   const response = await request(app)
    //     .delete('/api/delete/bobot-cpmk/999/CPMK-NOTFOUND')
    //
    //   expect(response.statusCode).toBe(404)
    // })

    it('should fail with invalid id_mk_periode format', async () => {
      const response = await request(app)
        .delete(`/api/delete/bobot-cpmk/invalid/${testCpmk.id_cpmk}`)

      expect(response.statusCode).toBe(400)
    })
  })
})
