// const prisma = require('../../../prisma/prisma')
//
// const findAll = async () => {
//   return await prisma.pl.findMany({
//     orderBy: { id_pl: 'asc' },
//   })
// }
//
// const findById = async (paramData) => {
//   const { id_pl } = paramData
//
//   return await prisma.pl.findUnique({
//     where: { id_pl },
//   })
// }
//
// const create = async (plData) => {
//   return await prisma.pl.create({
//     data: plData,
//   })
// }
//
// const update = async (paramData, plData) => {
//   const { id_pl } = paramData
//
//   return await prisma.pl.update({
//     where: { id_pl },
//     data: plData,
//   })
//
// }
//
// const deleteById = async (paramData) => {
//   const { id_pl } = paramData
//
//   return await prisma.pl.delete({
//     where: { id_pl },
//   })
// }
//
// module.exports = {
//   findAll,
//   findById,
//   create,
//   update,
//   deleteById,
// }

const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM pl ORDER BY id_pl')

  return result.rows
}

const findById = async (paramData) => {
  const { id_pl } = paramData
  const result = await pool.query('SELECT * FROM pl WHERE id_pl = $1', [id_pl])

  return result.rows.length > 0 ? result.rows[0] : null
}

const create = async (plData) => {
  const { id_pl, deskripsi } = plData
  const result = await pool.query('INSERT INTO pl (id_pl, deskripsi) VALUES ($1, $2) RETURNING *', [id_pl, deskripsi])

  return result.rows[0]
}

const update = async (paramData, plData) => {
  const { id_pl } = paramData
  const { deskripsi } = plData
  const result = await pool.query('UPDATE pl SET deskripsi = $1 WHERE id_pl = $2 RETURNING *', [deskripsi, id_pl])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteById = async (paramData) => {
  const { id_pl } = paramData
  const result = await pool.query('DELETE FROM pl WHERE id_pl = $1 RETURNING id_pl', [id_pl])

  return result.rows.length > 0
}

module.exports = {
  findAll,
  findById,
  create,
  update,
  deleteById,
}
