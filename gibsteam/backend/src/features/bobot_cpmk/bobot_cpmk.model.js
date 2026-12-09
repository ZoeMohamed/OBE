const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM bobot_cpmk ORDER BY id_mk_periode ASC, id_cpmk ASC')

  return result.rows
}

const findById = async (paramData) => {
  const { id_mk_periode, id_cpmk } = paramData

  const result = await pool.query(
    'SELECT * FROM bobot_cpmk WHERE id_mk_periode = $1 AND id_cpmk = $2',
    [id_mk_periode, id_cpmk],
  )

  return result.rows.length > 0 ? result.rows[0] : null
}

const findByMkPeriodeId = async (queryData) => {
  const { id_mk_periode } = queryData

  const result = await pool.query(
    'SELECT * FROM bobot_cpmk WHERE id_mk_periode = $1 ORDER BY id_cpmk ASC',
    [id_mk_periode],
  )

  return result.rows
}

const findByCpmkId = async (queryData) => {
  const { id_cpmk } = queryData

  const result = await pool.query(
    'SELECT * FROM bobot_cpmk WHERE id_cpmk = $1 ORDER BY id_mk_periode ASC',
    [id_cpmk],
  )

  return result.rows
}

const create = async (bobotCpmkData) => {
  const { id_mk_periode, id_cpmk, bobot_persen } = bobotCpmkData

  const query = `
    INSERT INTO bobot_cpmk (id_mk_periode, id_cpmk, bobot_persen) 
    VALUES ($1, $2, $3) 
    RETURNING *
  `

  const result = await pool.query(query, [id_mk_periode, id_cpmk, bobot_persen])

  return result.rows[0]
}

const update = async (paramData, bobotCpmkData) => {
  const { id_mk_periode, id_cpmk } = paramData
  const { bobot_persen } = bobotCpmkData

  const query = `
    UPDATE bobot_cpmk 
    SET bobot_persen = $1 
    WHERE id_mk_periode = $2 AND id_cpmk = $3 
    RETURNING *
  `

  const result = await pool.query(query, [bobot_persen, id_mk_periode, id_cpmk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_mk_periode, id_cpmk } = paramData

  const query = `
    DELETE FROM bobot_cpmk 
    WHERE id_mk_periode = $1 AND id_cpmk = $2 
    RETURNING id_mk_periode
  `

  const result = await pool.query(query, [id_mk_periode, id_cpmk])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  findByMkPeriodeId,
  findByCpmkId,
  create,
  update,
  deleteById,
}
