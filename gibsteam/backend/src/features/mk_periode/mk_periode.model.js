const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM mk_periode ORDER BY id_mk_periode ASC')

  return result.rows
}

const findById = async (paramData) => {
  const { id_mk_periode } = paramData
  const result = await pool.query(
    'SELECT * FROM mk_periode WHERE id_mk_periode = $1',
    [id_mk_periode],
  )

  return result.rows.length > 0 ? result.rows[0] : null
}

// Tambahkan fungsi ini untuk filtering kurikulum
const findByKurikulumId = async (queryData) => {
  const { id_kurikulum } = queryData
  const result = await pool.query(
    'SELECT * FROM mk_periode WHERE id_kurikulum = $1 ORDER BY id_mk_periode ASC',
    [id_kurikulum],
  )

  return result.rows
}

const findByKodeMk = async (queryData) => {
  const { kode_mk } = queryData
  const result = await pool.query(
    'SELECT * FROM mk_periode WHERE kode_mk = $1 ORDER BY id_mk_periode ASC',
    [kode_mk],
  )

  return result.rows
}

const findByPeriodeId = async (queryData) => {
  const { id_periode } = queryData
  const result = await pool.query(
    'SELECT * FROM mk_periode WHERE id_periode = $1 ORDER BY kode_mk ASC',
    [id_periode],
  )

  return result.rows
}

// Tambahkan findByCombination (diperlukan saat create untuk validasi duplikat)
const findByCombination = async (mkPeriodeData) => {
  const { id_kurikulum, kode_mk, id_periode } = mkPeriodeData
  const query = `
    SELECT * FROM mk_periode
    WHERE id_kurikulum = $1 AND kode_mk = $2 AND id_periode = $3
  `
  const result = await pool.query(query, [id_kurikulum, kode_mk, id_periode])

  return result.rows.length > 0 ? result.rows[0] : null
}

// Tambahkan findIdMkPeriode (diperlukan oleh service)
const findIdMkPeriode = async (queryData) => {
  const { id_periode, kode_mk } = queryData
  const query = `
    SELECT * FROM mk_periode 
    WHERE id_periode = $1 AND kode_mk = $2
  `
  const result = await pool.query(query, [id_periode, kode_mk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const create = async (mkPeriodeData) => {
  const { id_kurikulum, kode_mk, id_periode, sks, jenis_mk } = mkPeriodeData
  const query = `
    INSERT INTO mk_periode (id_kurikulum, kode_mk, id_periode, sks, jenis_mk)
    VALUES ($1, $2, $3, $4, $5)
    RETURNING *
  `
  const result = await pool.query(query, [id_kurikulum, kode_mk, id_periode, sks, jenis_mk])

  return result.rows[0]
}

// UPDATE DINAMIS (PENTING UNTUK MEMPERBAIKI ERROR 400/500 PADA TEST)
const update = async (paramData, mkPeriodeData) => {
  const { id_mk_periode } = paramData

  // List field yang diizinkan untuk di-update
  const fields = ['id_kurikulum', 'kode_mk', 'id_periode', 'sks', 'jenis_mk']
  const updates = []
  const values = []
  let index = 1

  fields.forEach((field) => {
    if (mkPeriodeData[field] !== undefined) {
      updates.push(`${field} = $${index}`)
      values.push(mkPeriodeData[field])
      index++
    }
  })

  // Jika tidak ada data yang dikirim untuk diupdate
  if (updates.length === 0) return null

  values.push(id_mk_periode)

  const query = `
    UPDATE mk_periode
    SET ${updates.join(', ')}
    WHERE id_mk_periode = $${index}
    RETURNING *
  `

  const result = await pool.query(query, values)

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_mk_periode } = paramData
  const query = 'DELETE FROM mk_periode WHERE id_mk_periode = $1 RETURNING id_mk_periode'
  const result = await pool.query(query, [id_mk_periode])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  findByKurikulumId, // <-- Pastikan diexport
  findByKodeMk,
  findByPeriodeId,
  findByCombination,
  findIdMkPeriode,
  create,
  update,
  deleteById,
}
