const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM nilai_cpmk ORDER BY nim ASC, id_mk_periode ASC, id_cpmk ASC')

  return result.rows
}

const findById = async (paramData) => {
  const { nim, id_mk_periode, id_cpmk } = paramData

  const result = await pool.query(
    'SELECT * FROM nilai_cpmk WHERE nim = $1 AND id_mk_periode = $2 AND id_cpmk = $3',
    [nim, id_mk_periode, id_cpmk],
  )

  return result.rows.length > 0 ? result.rows[0] : null
}

const findByNim = async (queryData) => {
  const { nim } = queryData

  const result = await pool.query(
    'SELECT * FROM nilai_cpmk WHERE nim = $1 ORDER BY id_mk_periode ASC, id_cpmk ASC',
    [nim],
  )

  return result.rows
}

const findByMkPeriodeId = async (queryData) => {
  const { id_mk_periode } = queryData

  const result = await pool.query(
    'SELECT * FROM nilai_cpmk WHERE id_mk_periode = $1 ORDER BY nim ASC, id_cpmk ASC',
    [id_mk_periode],
  )

  return result.rows
}

const findByCpmkId = async (queryData) => {
  const { id_cpmk } = queryData

  const result = await pool.query(
    'SELECT * FROM nilai_cpmk WHERE id_cpmk = $1 ORDER BY nim ASC, id_mk_periode ASC',
    [id_cpmk],
  )

  return result.rows
}

const create = async (nilaiCpmkData) => {
  const { nim, id_mk_periode, id_cpmk, nilai } = nilaiCpmkData

  const query = `
    INSERT INTO nilai_cpmk (nim, id_mk_periode, id_cpmk, nilai) 
    VALUES ($1, $2, $3, $4) 
    RETURNING *
  `

  const result = await pool.query(query, [nim, id_mk_periode, id_cpmk, nilai])

  return result.rows[0]
}

const bulkCreate = async (nilaiCpmkDataArray, client) => {
  if (!nilaiCpmkDataArray || nilaiCpmkDataArray.length === 0) {
    return []
  }

  const values = []
  const placeholders = []

  nilaiCpmkDataArray.forEach((data, index) => {
    const offset = index * 4

    placeholders.push(`($${offset + 1}, $${offset + 2}, $${offset + 3}, $${offset + 4})`)
    values.push(data.nim, data.id_mk_periode, data.id_cpmk, data.nilai)
  })

  const query = `
    INSERT INTO nilai_cpmk (nim, id_mk_periode, id_cpmk, nilai) 
    VALUES ${placeholders.join(', ')}
    RETURNING *
  `

  const result = await client.query(query, values)

  return result.rows
}

const update = async (paramData, nilaiCpmkData) => {
  const { nim, id_mk_periode, id_cpmk } = paramData
  const { nilai } = nilaiCpmkData

  const query = `
    UPDATE nilai_cpmk 
    SET nilai = $1 
    WHERE nim = $2 AND id_mk_periode = $3 AND id_cpmk = $4 
    RETURNING *
  `

  const result = await pool.query(query, [nilai, nim, id_mk_periode, id_cpmk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { nim, id_mk_periode, id_cpmk } = paramData

  const query = `
    DELETE FROM nilai_cpmk 
    WHERE nim = $1 AND id_mk_periode = $2 AND id_cpmk = $3 
    RETURNING nim
  `

  const result = await pool.query(query, [nim, id_mk_periode, id_cpmk])

  return result.rows.length > 0
}

const deleteByNimAndMkPeriode = async (nim, id_mk_periode, client) => {
  const query = `
    DELETE FROM nilai_cpmk 
    WHERE nim = $1 AND id_mk_periode = $2
  `

  const result = await client.query(query, [nim, id_mk_periode])

  return result.rowCount
}

module.exports = {
  findAll,
  findById,
  findByNim,
  findByMkPeriodeId,
  findByCpmkId,
  create,
  bulkCreate,
  update,
  deleteById,
  deleteByNimAndMkPeriode,
}
