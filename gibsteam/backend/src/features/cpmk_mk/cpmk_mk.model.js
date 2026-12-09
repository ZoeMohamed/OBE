const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM cpmk_mk')

  return result.rows
}

const findByCpmkId = async (id_cpmk) => {
  const result = await pool.query('SELECT * FROM cpmk_mk WHERE id_cpmk = $1', [id_cpmk])

  return result.rows
}

const findByMkId = async (kode_mk) => {
  const result = await pool.query(
    'SELECT * FROM cpmk_mk WHERE id_mk = $1 ORDER BY id_cpmk ASC',
    [kode_mk],
  )

  return result.rows
}

const create = async (cpmkMkData) => {
  const { id_cpmk, id_mk } = cpmkMkData
  const query = 'INSERT INTO cpmk_mk (id_cpmk, id_mk) VALUES ($1, $2) RETURNING *'
  const result = await pool.query(query, [id_cpmk, id_mk])

  return result.rows[0]
}

const deleteAssociation = async (cpmkMkData) => {
  const { id_cpmk, id_mk } = cpmkMkData
  const query = 'DELETE FROM cpmk_mk WHERE id_cpmk = $1 AND id_mk = $2 RETURNING *'
  const result = await pool.query(query, [id_cpmk, id_mk])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findByCpmkId,
  findByMkId,
  create,
  deleteAssociation,
}
