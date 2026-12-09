// const prisma = require('../../../prisma/prisma')
//
// const getAllPeriode = async () => {
//   return await prisma.periode.findMany({
//     orderBy: { id_periode: 'desc' },
//   })
// }
//
// const getPeriodeById = async (paramData) => {
//   const { id_periode } = paramData
//
//   return await prisma.periode.findUnique({
//     where: { id_periode },
//   })
// }
//
// const createPeriode = async (periodeData) => {
//   return await prisma.periode.create({
//     data: periodeData,
//   })
// }
//
// const updatePeriode = async (paramData, periodeData) => {
//   const { id_periode } = paramData
//
//   // First check if the periode exists
//   const existing = await prisma.periode.findUnique({
//     where: { id_periode },
//   })
//
//   if (!existing) {
//     return null
//   }
//
//   // Delete the old record
//   await prisma.periode.delete({
//     where: { id_periode },
//   })
//
//   // Create new record with updated id_periode
//   return await prisma.periode.create({
//     data: {
//       id_periode: periodeData.id_periode,
//     },
//   })
// }
//
// const deletePeriode = async (paramData) => {
//   const { id_periode } = paramData
//
//   try {
//     await prisma.periode.delete({
//       where: { id_periode },
//     })
//
//     return true
//   } catch (error) {
//     if (error.code === 'P2025') {
//       return false
//     }
//
//     throw error
//   }
// }
//
// module.exports = {
//   getAllPeriode,
//   getPeriodeById,
//   createPeriode,
//   updatePeriode,
//   deletePeriode,
// }

const pool = require('../../../utils/config/database')

const getAllPeriode = async () => {
  const result = await pool.query('SELECT * FROM periode ORDER BY id_periode DESC')

  return result.rows
}

const getPeriodeById = async (paramData) => {
  const { id_periode } = paramData

  const result = await pool.query('SELECT * FROM periode WHERE id_periode = $1', [id_periode])

  return result.rows.length > 0 ? result.rows[0] : null
}

const createPeriode = async (periodeData) => {
  const { id_periode } = periodeData

  const query = 'INSERT INTO periode (id_periode) VALUES ($1) RETURNING *'
  const result = await pool.query(query, [id_periode])

  return result.rows[0]
}

const updatePeriode = async (paramData, periodeData) => {
  const { id_periode } = paramData
  const { id_periode: new_id_periode } = periodeData

  // Check if the periode exists
  const checkResult = await pool.query('SELECT * FROM periode WHERE id_periode = $1', [id_periode])

  if (checkResult.rows.length === 0) {
    return null
  }

  // Delete the old record
  await pool.query('DELETE FROM periode WHERE id_periode = $1', [id_periode])

  // Create new record with updated id_periode
  const insertQuery = 'INSERT INTO periode (id_periode) VALUES ($1) RETURNING *'
  const insertResult = await pool.query(insertQuery, [new_id_periode])

  return insertResult.rows[0]
}

const deletePeriode = async (paramData) => {
  const { id_periode } = paramData

  const query = 'DELETE FROM periode WHERE id_periode = $1 RETURNING id_periode'
  const result = await pool.query(query, [id_periode])

  return result.rows.length > 0
}

module.exports = {
  getAllPeriode,
  getPeriodeById,
  createPeriode,
  updatePeriode,
  deletePeriode,
}
