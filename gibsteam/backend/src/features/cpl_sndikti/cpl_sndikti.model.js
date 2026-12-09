const pool = require('../../../config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM cpl_sndikti ORDER BY id_sn')

  return result.rows
}

const findById = async (paramData) => {
  const { id_sn } = paramData
  const result = await pool.query('SELECT * FROM cpl_sndikti WHERE id_sn = $1', [id_sn])

  return result.rows.length > 0 ? result.rows[0] : null
}

const findByCplId = async (queryData) => {
  const { id_cpl } = queryData
  const result = await pool.query('SELECT * FROM cpl_sndikti WHERE id_cpl = $1 ORDER BY id_sn', [id_cpl])

  return result.rows
}

const create = async (cplSndiktiData) => {
  const { id_sn, aspek, deskripsi, id_cpl } = cplSndiktiData
  const query = 'INSERT INTO cpl_sndikti (id_sn, aspek, deskripsi, id_cpl) VALUES ($1, $2, $3, $4) RETURNING *'
  const result = await pool.query(query, [id_sn, aspek, deskripsi, id_cpl])

  return result.rows[0]
}

const update = async (paramData, cplSndiktiData) => {
  const { id_sn } = paramData
  const { aspek, deskripsi, id_cpl } = cplSndiktiData
  const query = 'UPDATE cpl_sndikti SET aspek = $1, deskripsi = $2, id_cpl = $3 WHERE id_sn = $4 RETURNING *'
  const result = await pool.query(query, [aspek, deskripsi, id_cpl, id_sn])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_sn } = paramData
  const query = 'DELETE FROM cpl_sndikti WHERE id_sn = $1 RETURNING id_sn'
  const result = await pool.query(query, [id_sn])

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
