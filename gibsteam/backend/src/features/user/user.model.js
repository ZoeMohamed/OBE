// const prisma = require('../../../prisma/prisma')
//
// const findUserByNipDosen = async (userData) => {
//   const { nip } = userData
//
//   return await prisma.dosen.findUnique({
//     where: { nip },
//   })
// }
//
// const findUserByNimMahasiswa = async (userData) => {
//   const { nim } = userData
//
//   return await prisma.mahasiswa.findUnique({
//     where: { nim },
//   })
// }
//
// const createUserDosen = async (userData) => {
//   return await prisma.dosen.create({
//     data: userData,
//   })
// }
//
// const createUserMahasiswa = async (userData) => {
//   return await prisma.mahasiswa.update({
//     where: { nim: userData.nim },
//     data: userData,
//   })
// }
//
// module.exports = {
//   findUserByNipDosen,
//   findUserByNimMahasiswa,
//   createUserDosen,
//   createUserMahasiswa,
// }

const pool = require('../../../utils/config/database')

const findUserByNipDosen = async (userData) => {
  const { nip } = userData

  const result = await pool.query('SELECT * FROM dosen WHERE nip = $1', [nip])

  return result.rows.length > 0 ? result.rows[0] : null
}

const findUserByNimMahasiswa = async (userData) => {
  const { nim } = userData

  const result = await pool.query('SELECT * FROM mahasiswa WHERE nim = $1', [nim])

  return result.rows.length > 0 ? result.rows[0] : null
}

const createUserDosen = async (userData) => {
  const { nip, nama, password, role } = userData

  const query = `
    INSERT INTO dosen (nip, nama, password, role) 
    VALUES ($1, $2, $3, $4) 
    RETURNING *
  `

  const result = await pool.query(query, [nip, nama, password, role])

  return result.rows[0]
}

const createUserMahasiswa = async (userData) => {
  const { nim, password } = userData

  const query = `
    UPDATE mahasiswa 
    SET password = $1 
    WHERE nim = $2 
    RETURNING *
  `

  const result = await pool.query(query, [password, nim])

  return result.rows[0]
}

module.exports = {
  findUserByNipDosen,
  findUserByNimMahasiswa,
  createUserDosen,
  createUserMahasiswa,
}
