const pool = require('../../../config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM kurikulum ORDER BY id_kurikulum')

  return result.rows
}

const findById = async (paramData) => {
  const { id_kurikulum } = paramData
  const result = await pool.query('SELECT * FROM kurikulum WHERE id_kurikulum = $1', [id_kurikulum])

  return result.rows.length > 0 ? result.rows[0] : null
}

const create = async (kurikulumData) => {
  const { id_kurikulum, nama_kurikulum, tahun_mulai, jumlah_sks_minimal } = kurikulumData
  const query = 'INSERT INTO kurikulum (id_kurikulum, nama_kurikulum, tahun_mulai, jumlah_sks_minimal) VALUES ($1, $2, $3, $4) RETURNING *'
  const values = [id_kurikulum, nama_kurikulum, tahun_mulai, jumlah_sks_minimal]
  const result = await pool.query(query, values)

  return result.rows[0]
}

const update = async (paramData, kurikulumData) => {
  const { id_kurikulum } = paramData
  const { nama_kurikulum, tahun_mulai, jumlah_sks_minimal } = kurikulumData
  const query = `
    UPDATE kurikulum 
    SET nama_kurikulum = $1, tahun_mulai = $2, jumlah_sks_minimal = $3
    WHERE id_kurikulum = $4 
    RETURNING *
  `
  const values = [nama_kurikulum, tahun_mulai, jumlah_sks_minimal, id_kurikulum]
  const result = await pool.query(query, values)

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_kurikulum } = paramData
  const query = 'DELETE FROM kurikulum WHERE id_kurikulum = $1 RETURNING id_kurikulum'
  const result = await pool.query(query, [id_kurikulum])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  create,
  update,
  deleteById,
}
