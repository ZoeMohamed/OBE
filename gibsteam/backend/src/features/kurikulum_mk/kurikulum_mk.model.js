// const prisma = require('../../../prisma/prisma')
//
// const getAllKurikulumMk = async () => {
//   return await prisma.kurikulum_mk.findMany({
//     orderBy: [
//       { id_kurikulum: 'asc' },
//       { semester: 'asc' },
//       { kode_mk: 'asc' },
//     ],
//   })
// }
//
// const getKurikulumMkByKurikulumId = async (queryData) => {
//   const { id_kurikulum } = queryData
//
//   return await prisma.kurikulum_mk.findMany({
//     where: { id_kurikulum },
//     orderBy: [
//       { semester: 'asc' },
//       { kode_mk: 'asc' },
//     ],
//   })
// }
//
// const getKurikulumMkByMkId = async (queryData) => {
//   const { kode_mk } = queryData
//
//   return await prisma.kurikulum_mk.findMany({
//     where: { kode_mk },
//     orderBy: [
//       { id_kurikulum: 'asc' },
//     ],
//   })
// }
//
// const getKurikulumMkById = async (params) => {
//   const { id_kurikulum, kode_mk } = params
//
//   return await prisma.kurikulum_mk.findUnique({
//     where: {
//       id_kurikulum_kode_mk: {
//         id_kurikulum,
//         kode_mk,
//       },
//     },
//   })
// }
//
// const createKurikulumMk = async (kurikulumMkData) => {
//   const { id_kurikulum, kode_mk, sks, semester } = kurikulumMkData
//
//   return await prisma.kurikulum_mk.create({
//     data: {
//       id_kurikulum,
//       kode_mk,
//       sks,
//       semester,
//     },
//   })
// }
//
// const updateKurikulumMk = async (params, kurikulumMkData) => {
//   const { id_kurikulum, kode_mk } = params
//   const { sks, semester } = kurikulumMkData
//
//   return await prisma.kurikulum_mk.update({
//     where: {
//       id_kurikulum_kode_mk: {
//         id_kurikulum,
//         kode_mk,
//       },
//     },
//     data: {
//       sks,
//       semester,
//     },
//   })
// }
//
// const deleteKurikulumMk = async (params) => {
//   const { id_kurikulum, kode_mk } = params
//
//   await prisma.kurikulum_mk.delete({
//     where: {
//       id_kurikulum_kode_mk: {
//         id_kurikulum,
//         kode_mk,
//       },
//     },
//   })
//
//   return true
// }
//
// module.exports = {
//   getAllKurikulumMk,
//   getKurikulumMkByKurikulumId,
//   getKurikulumMkByMkId,
//   getKurikulumMkById,
//   createKurikulumMk,
//   updateKurikulumMk,
//   deleteKurikulumMk,
// }

const pool = require('../../../utils/config/database')

const getAllKurikulumMk = async () => {
  const result = await pool.query(`
    SELECT * FROM kurikulum_mk 
    ORDER BY id_kurikulum ASC, semester ASC, kode_mk ASC
  `)

  return result.rows
}

const getKurikulumMkByKurikulumId = async (queryData) => {
  const { id_kurikulum } = queryData

  const result = await pool.query(`
    SELECT * FROM kurikulum_mk 
    WHERE id_kurikulum = $1 
    ORDER BY semester ASC, kode_mk ASC
  `, [id_kurikulum])

  return result.rows
}

const getKurikulumMkByMkId = async (queryData) => {
  const { kode_mk } = queryData

  const result = await pool.query(`
    SELECT * FROM kurikulum_mk 
    WHERE kode_mk = $1 
    ORDER BY id_kurikulum ASC
  `, [kode_mk])

  return result.rows
}

const getKurikulumMkById = async (params) => {
  const { id_kurikulum, kode_mk } = params

  const result = await pool.query(`
    SELECT * FROM kurikulum_mk 
    WHERE id_kurikulum = $1 AND kode_mk = $2
  `, [id_kurikulum, kode_mk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const createKurikulumMk = async (kurikulumMkData) => {
  const { id_kurikulum, kode_mk, sks, semester } = kurikulumMkData

  const query = `
    INSERT INTO kurikulum_mk (id_kurikulum, kode_mk, sks, semester) 
    VALUES ($1, $2, $3, $4) 
    RETURNING *
  `

  const result = await pool.query(query, [id_kurikulum, kode_mk, sks, semester])

  return result.rows[0]
}

const updateKurikulumMk = async (params, kurikulumMkData) => {
  const { id_kurikulum, kode_mk } = params
  const { sks, semester } = kurikulumMkData

  const query = `
    UPDATE kurikulum_mk 
    SET sks = $1, semester = $2 
    WHERE id_kurikulum = $3 AND kode_mk = $4 
    RETURNING *
  `

  const result = await pool.query(query, [sks, semester, id_kurikulum, kode_mk])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteKurikulumMk = async (params) => {
  const { id_kurikulum, kode_mk } = params

  const query = `
    DELETE FROM kurikulum_mk 
    WHERE id_kurikulum = $1 AND kode_mk = $2 
    RETURNING *
  `

  const result = await pool.query(query, [id_kurikulum, kode_mk])

  return result.rows.length > 0
}

module.exports = {
  getAllKurikulumMk,
  getKurikulumMkByKurikulumId,
  getKurikulumMkByMkId,
  getKurikulumMkById,
  createKurikulumMk,
  updateKurikulumMk,
  deleteKurikulumMk,
}
