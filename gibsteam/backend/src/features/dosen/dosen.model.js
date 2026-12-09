const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT nip, nama, role FROM dosen ORDER BY nip ASC')

  return result.rows
}

module.exports = {
  findAll,
}
