// const prisma = require('../../../prisma/prisma')
//
// const findAll = async () => {
//   return await prisma.mk.findMany({
//     orderBy: { kode_mk: 'asc' },
//   })
// }
//
// const findById = async (paramData) => {
//   const { id } = paramData
//
//   return await prisma.mk.findUnique({
//     where: { kode_mk: id },
//   })
// }
//
// const findByKodeMk = async (mkData) => {
//   const { kode_mk } = mkData
//
//   return await prisma.mk.findUnique({
//     where: { kode_mk },
//   })
// }
//
// const create = async (mkData) => {
//   return await prisma.mk.create({
//     data: mkData,
//   })
// }
//
// const update = async (paramData, mkData) => {
//   const { id } = paramData
//
//   return await prisma.mk.update({
//     where: { kode_mk: id },
//     data: mkData,
//   })
// }
//
// const deleteById = async (paramData) => {
//   const { id } = paramData
//
//   return await prisma.mk.delete({
//     where: { kode_mk: id },
//   })
// }
//
// module.exports = {
//   findByKodeMk,
//   findAll,
//   findById,
//   create,
//   update,
//   deleteById,
// }

const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM mk ORDER BY kode_mk ASC')

  return result.rows
}

const findById = async (paramData) => {
  const { id } = paramData

  const result = await pool.query('SELECT * FROM mk WHERE kode_mk = $1', [id])

  return result.rows.length > 0 ? result.rows[0] : null
}

const findByKodeMk = async (mkData) => {
  const { kode_mk } = mkData

  const result = await pool.query('SELECT * FROM mk WHERE kode_mk = $1', [kode_mk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const create = async (mkData) => {
  const { kode_mk, nama_mk, deskripsi } = mkData

  const query = 'INSERT INTO mk (kode_mk, nama_mk, deskripsi) VALUES ($1, $2, $3) RETURNING *'
  const result = await pool.query(query, [kode_mk, nama_mk, deskripsi])

  return result.rows[0]
}

const update = async (paramData, mkData) => {
  const { id } = paramData
  const { nama_mk, deskripsi } = mkData

  const query = 'UPDATE mk SET nama_mk = $1, deskripsi = $2 WHERE kode_mk = $3 RETURNING *'
  const result = await pool.query(query, [nama_mk, deskripsi, id])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id } = paramData

  const query = 'DELETE FROM mk WHERE kode_mk = $1 RETURNING kode_mk'
  const result = await pool.query(query, [id])

  return result.rows.length > 0 ? result.rows[0] : null
}

module.exports = {
  findByKodeMk,
  findAll,
  findById,
  create,
  update,
  deleteById,
}
