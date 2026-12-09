const pool = require('../../../config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM cpl_bk')

  return result.rows
}

const findByCplId = async (id_cpl) => {
  const result = await pool.query('SELECT * FROM cpl_bk WHERE id_cpl = $1', [id_cpl])

  return result.rows
}

const findByBkId = async (id_bk) => {
  const result = await pool.query('SELECT * FROM cpl_bk WHERE id_bk = $1', [id_bk])

  return result.rows
}

const findByCplAndBkId = async (id_cpl, id_bk) => {
  const result = await pool.query('SELECT * FROM cpl_bk WHERE id_cpl = $1 AND id_bk = $2', [id_cpl, id_bk])

  return result.rows[0]
}

const create = async (cplBkData) => {
  const { id_cpl, id_bk } = cplBkData
  const query = 'INSERT INTO cpl_bk (id_cpl, id_bk) VALUES ($1, $2) RETURNING *'
  const result = await pool.query(query, [id_cpl, id_bk])

  return result.rows[0]
}

const update = async (id_cpl_lama, id_bk_lama, cplBkData) => {
  const { id_cpl_baru, id_bk_baru } = cplBkData
  const query = 'UPDATE cpl_bk SET id_cpl = $1, id_bk = $2 WHERE id_cpl = $3 AND id_bk = $4 RETURNING *'
  const result = await pool.query(query, [id_cpl_baru, id_bk_baru, id_cpl_lama, id_bk_lama])

  return result.rows[0]
}

const deleteAssociation = async (cplBkData) => {
  const { id_cpl, id_bk } = cplBkData
  const query = 'DELETE FROM cpl_bk WHERE id_cpl = $1 AND id_bk = $2 RETURNING *'
  const result = await pool.query(query, [id_cpl, id_bk])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findByCplId,
  findByBkId,
  findByCplAndBkId,
  create,
  update,
  deleteAssociation,
}
