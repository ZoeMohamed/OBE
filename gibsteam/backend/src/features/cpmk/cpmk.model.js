const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM cpmk ORDER BY id_cpmk')

  return result.rows
}

const findById = async (paramData) => {
  const { id_cpmk } = paramData
  const result = await pool.query('SELECT * FROM cpmk WHERE id_cpmk = $1', [id_cpmk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const findByCplId = async (cpmkData) => {
  const { id_cpl } = cpmkData
  const result = await pool.query('SELECT * FROM cpmk WHERE id_cpl = $1 ORDER BY id_cpmk', [id_cpl])

  return result.rows
}

const create = async (cpmkData) => {
  const { id_cpmk, deskripsi, id_cpl } = cpmkData
  const query = 'INSERT INTO cpmk (id_cpmk, deskripsi, id_cpl) VALUES ($1, $2, $3) RETURNING *'
  const result = await pool.query(query, [id_cpmk, deskripsi, id_cpl])

  return result.rows[0]
}

const update = async (paramData, cpmkData) => {
  const { id_cpmk } = paramData
  const { deskripsi, id_cpl } = cpmkData
  const query = 'UPDATE cpmk SET deskripsi = $1, id_cpl = $2 WHERE id_cpmk = $3 RETURNING *'
  const result = await pool.query(query, [deskripsi, id_cpl, id_cpmk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_cpmk } = paramData
  const query = 'DELETE FROM cpmk WHERE id_cpmk = $1 RETURNING id_cpmk'
  const result = await pool.query(query, [id_cpmk])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  findByCplId,
  create,
  update,
  deleteById,
}
