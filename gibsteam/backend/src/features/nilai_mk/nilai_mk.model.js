const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM nilai_mk ORDER BY nim ASC')

  return result.rows
}

const findById = async (paramData) => {
  const { nim, id_mk_periode } = paramData

  const result = await pool.query(
    'SELECT * FROM nilai_mk WHERE nim = $1 AND id_mk_periode = $2',
    [nim, id_mk_periode],
  )

  return result.rows.length > 0 ? result.rows[0] : null
}

const findByNim = async (queryData) => {
  const { nim } = queryData

  const result = await pool.query(
    'SELECT * FROM nilai_mk WHERE nim = $1 ORDER BY id_mk_periode ASC',
    [nim],
  )

  return result.rows
}

const findByMkPeriodeId = async (queryData) => {
  const { id_mk_periode } = queryData

  const result = await pool.query(
    'SELECT * FROM nilai_mk WHERE id_mk_periode = $1 ORDER BY nim ASC',
    [id_mk_periode],
  )

  return result.rows
}

const create = async (nilaiMkData, client = null) => {
  const { nim, id_mk_periode, nilai_akhir } = nilaiMkData

  const query = `
    INSERT INTO nilai_mk (nim, id_mk_periode, nilai_akhir) 
    VALUES ($1, $2, $3) 
    RETURNING *
  `

  const dbClient = client || pool
  const result = await dbClient.query(query, [nim, id_mk_periode, nilai_akhir])

  return { ...result.rows[0], nilai_akhir: parseFloat(result.rows[0].nilai_akhir) }
}

const update = async (paramData, nilaiMkData, client = null) => {
  const { nim, id_mk_periode } = paramData
  const { nilai_akhir } = nilaiMkData

  const query = `
    UPDATE nilai_mk 
    SET nilai_akhir = $1 
    WHERE nim = $2 AND id_mk_periode = $3 
    RETURNING *
  `

  const dbClient = client || pool
  const result = await dbClient.query(query, [nilai_akhir, nim, id_mk_periode])

  return result.rows.length > 0
    ? { ...result.rows[0], nilai_akhir: parseFloat(result.rows[0].nilai_akhir) }
    : null
}

const deleteById = async (paramData, client = null) => {
  const { nim, id_mk_periode } = paramData

  const query = `
    DELETE FROM nilai_mk 
    WHERE nim = $1 AND id_mk_periode = $2 
    RETURNING nim
  `

  const dbClient = client || pool
  const result = await dbClient.query(query, [nim, id_mk_periode])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  findByNim,
  findByMkPeriodeId,
  create,
  update,
  deleteById,
}
