const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM dosen_wali ORDER BY nip ASC, nim ASC')

  return result.rows
}

const findAllNimByNip = async (dosenWaliData) => {
  const { nip } = dosenWaliData
  const result = await pool.query('SELECT * FROM dosen_wali WHERE nip = $1', [nip])

  return result.rows
}

const findByNipAndNim = async (dosenWaliData) => {
  const { nip, nim } = dosenWaliData
  const result = await pool.query(
    'SELECT * FROM dosen_wali WHERE nip = $1 AND nim = $2',
    [nip, nim],
  )

  return result.rows.length > 0 ? result.rows[0] : null
}

const create = async (dosenWaliData) => {
  const { nip, nim } = dosenWaliData
  const query = 'INSERT INTO dosen_wali (nip, nim) VALUES ($1, $2) RETURNING *'
  const result = await pool.query(query, [nip, nim])

  return result.rows[0]
}

const deleteAssociation = async (dosenWaliData) => {
  const { nip, nim } = dosenWaliData
  const query = 'DELETE FROM dosen_wali WHERE nip = $1 AND nim = $2 RETURNING *'
  const result = await pool.query(query, [nip, nim])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findAllNimByNip,
  findByNipAndNim,
  create,
  deleteAssociation,
}
