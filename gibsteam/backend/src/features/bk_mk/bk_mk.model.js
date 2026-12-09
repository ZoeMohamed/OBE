const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM bk_mk')

  return result.rows
}

const findByBkId = async (id_bk) => {
  const result = await pool.query('SELECT * FROM bk_mk WHERE id_bk = $1', [id_bk])

  return result.rows
}

const findByMkId = async (id_mk) => {
  const result = await pool.query('SELECT * FROM bk_mk WHERE id_mk = $1', [id_mk])

  return result.rows
}

const findByBkAndMkId = async (id_bk, id_mk) => {
  const result = await pool.query('SELECT * FROM bk_mk WHERE id_bk = $1 AND id_mk = $2', [id_bk, id_mk])

  return result.rows[0]
}

const create = async (bkMkData) => {
  const { id_bk, id_mk } = bkMkData
  const query = 'INSERT INTO bk_mk (id_bk, id_mk) VALUES ($1, $2) RETURNING *'
  const result = await pool.query(query, [id_bk, id_mk])

  return result.rows[0]
}

const update = async (id_bk_lama, id_mk_lama, bkMkData) => {
  const { id_bk_baru, id_mk_baru } = bkMkData
  const query = 'UPDATE bk_mk SET id_bk = $1, id_mk = $2 WHERE id_bk = $3 AND id_mk = $4 RETURNING *'
  const result = await pool.query(query, [id_bk_baru, id_mk_baru, id_bk_lama, id_mk_lama])

  return result.rows[0]
}

const deleteAssociation = async (bkMkData) => {
  const { id_bk, id_mk } = bkMkData

  const query = 'DELETE FROM bk_mk WHERE id_bk = $1 AND id_mk = $2 RETURNING *'
  const result = await pool.query(query, [id_bk, id_mk])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findByBkId,
  findByMkId,
  findByBkAndMkId,
  create,
  update,
  deleteAssociation,
}
