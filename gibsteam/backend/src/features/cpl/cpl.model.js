const pool = require('../../../config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM cpl ORDER BY id_cpl')

  return result.rows
}

const findById = async (paramData) => {
  const { id_cpl } = paramData
  const result = await pool.query('SELECT * FROM cpl WHERE id_cpl = $1', [id_cpl])

  return result.rows.length > 0 ? result.rows[0] : null
}

const findByPlId = async (queryData) => {
  const { id_pl } = queryData
  const result = await pool.query('SELECT * FROM cpl WHERE id_pl = $1 ORDER BY id_cpl', [id_pl])

  return result.rows
}

const create = async (cplData) => {
  const { id_cpl, deskripsi, id_pl } = cplData
  const query = 'INSERT INTO cpl (id_cpl, deskripsi, id_pl) VALUES ($1, $2, $3) RETURNING *'
  const result = await pool.query(query, [id_cpl, deskripsi, id_pl || null])

  return result.rows[0]
}

const update = async (paramData, cplData) => {
  const { id_cpl } = paramData
  const { deskripsi, id_pl } = cplData
  const query = 'UPDATE cpl SET deskripsi = $1, id_pl = $2 WHERE id_cpl = $3 RETURNING *'
  const result = await pool.query(query, [deskripsi, id_pl || null, id_cpl])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_cpl } = paramData
  const query = 'DELETE FROM cpl WHERE id_cpl = $1 RETURNING id_cpl'
  const result = await pool.query(query, [id_cpl])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  findByPlId,
  create,
  update,
  deleteById,
}
