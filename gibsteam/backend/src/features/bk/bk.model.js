const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM bk ORDER BY id_bk')

  return result.rows
}

const findById = async (paramData) => {
  const { id_bk } = paramData
  const result = await pool.query('SELECT * FROM bk WHERE id_bk = $1', [id_bk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const create = async (bkData) => {
  const { id_bk, nama, deskripsi } = bkData
  const query = 'INSERT INTO bk (id_bk, nama, deskripsi) VALUES ($1, $2, $3) RETURNING *'
  const values = [id_bk, nama, deskripsi]
  const result = await pool.query(query, values)

  return result.rows[0]
}

const update = async (paramData, bkData) => {
  const { id_bk } = paramData
  const { nama, deskripsi } = bkData
  const query = 'UPDATE bk SET nama = $1, deskripsi = $2 WHERE id_bk = $3 RETURNING *'
  const values = [nama, deskripsi, id_bk]
  const result = await pool.query(query, values)

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_bk } = paramData
  const query = 'DELETE FROM bk WHERE id_bk = $1 RETURNING id_bk'
  const result = await pool.query(query, [id_bk])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  create,
  update,
  deleteById,
}
