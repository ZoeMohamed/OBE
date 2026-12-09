// const prisma = require('../../../prisma/prisma')
// const findAll = async () => {
//   return await prisma.mahasiswa.findMany({
//     orderBy: { nim: 'asc' },
//   })
// }
//
// const getMahasiswaCplGradesInPeriode = async (paramData) => {
//   const { nim, periode } = paramData
//
//   return await prisma.$queryRaw`
//     SELECT
//       nm.id_periode,
//       cpl.id_cpl,
//       mhs.nim,
//       mhs.nama,
//       mk.nama_mk,
//       nm.nilai_akhir
//     FROM "nilai_mk" AS nm
//     INNER JOIN "mahasiswa" AS mhs ON mhs.nim = nm.nim
//     INNER JOIN "mk" AS mk ON mk.kode_mk = nm.kode_mk
//     INNER JOIN "cpmk_mk" AS cmk ON cmk.id_mk = mk.kode_mk
//     INNER JOIN "cpmk" AS cpmk ON cpmk.id_cpmk = cmk.id_cpmk
//     INNER JOIN "cpl" AS cpl ON cpl.id_cpl = cpmk.id_cpl
//     WHERE
//       nm.nim = ${nim} AND
//       nm.id_periode = ${periode}
//     ORDER BY cpl.id_cpl asc;
//   `
// }
//
// const getMahasiswaAllCplGrades = async (paramData) => {
//   const { nim } = paramData
//
//   return await prisma.$queryRaw`
//     SELECT
//       nm.id_periode,
//       cpl.id_cpl,
//       mhs.nim,
//       mhs.nama,
//       mk.nama_mk,
//       nm.nilai_akhir
//     FROM "nilai_mk" AS nm
//     INNER JOIN "mahasiswa" AS mhs ON mhs.nim = nm.nim
//     INNER JOIN "mk" AS mk ON mk.kode_mk = nm.kode_mk
//     INNER JOIN "cpmk_mk" AS cmk ON cmk.id_mk = mk.kode_mk
//     INNER JOIN "cpmk" AS cpmk ON cpmk.id_cpmk = cmk.id_cpmk
//     INNER JOIN "cpl" AS cpl ON cpl.id_cpl = cpmk.id_cpl
//     WHERE
//       nm.nim = ${nim}
//     ORDER BY cpl.id_cpl asc;
//   `
// }
//
// const getMahasiswaPetaNilai = async (paramData) => {
//   const { nim } = paramData
//
//   return await prisma.$queryRaw`
//     SELECT * FROM get_nilai_cpl_by_nim(${nim});
//   `
// }
//
// const findByNim = async (paramData) => {
//   return await prisma.mahasiswa.findUnique({
//     where: { nim: paramData.nim },
//   })
// }
//
// const create = async (mahasiswaData) => {
//   return await prisma.mahasiswa.create({
//     data: mahasiswaData,
//   })
// }
//
// const update = async (paramData, mahasiswaData) => {
//   return await prisma.mahasiswa.update({
//     where: { nim: paramData.nim },
//     data: mahasiswaData,
//   })
// }
//
// const deleteByNim = async (paramData) => {
//   return await prisma.mahasiswa.delete({
//     where: { nim: paramData.nim },
//   })
// }
//
// module.exports = {
//   findAll,
//   findByNim,
//   create,
//   update,
//   deleteByNim,
//   getMahasiswaCplGradesInPeriode,
//   getMahasiswaAllCplGrades,
//   getMahasiswaPetaNilai,
// }

const pool = require('../../../utils/config/database')

const findAll = async () => {
  const result = await pool.query('SELECT * FROM mahasiswa ORDER BY nim ASC')

  return result.rows
}

const getMahasiswaCplGradesInPeriode = async (paramData) => {
  const { nim, periode } = paramData

  const result = await pool.query(`
    SELECT
      mp.id_periode,
      cpl.id_cpl,
      mhs.nim,
      mhs.nama,
      mk.nama_mk,
      nm.nilai_akhir
    FROM nilai_mk AS nm
    INNER JOIN mahasiswa AS mhs ON mhs.nim = nm.nim
    INNER JOIN mk_periode AS mp ON mp.id_mk_periode = nm.id_mk_periode
    INNER JOIN mk ON mk.kode_mk = mp.kode_mk
    INNER JOIN cpmk_mk AS cmk ON cmk.id_mk = mk.kode_mk
    INNER JOIN cpmk ON cpmk.id_cpmk = cmk.id_cpmk
    INNER JOIN cpl ON cpl.id_cpl = cpmk.id_cpl
    WHERE 
      nm.nim = $1 AND 
      mp.id_periode = $2
    ORDER BY cpl.id_cpl ASC
  `, [nim, periode])

  return result.rows
}

const getMahasiswaAllCplGrades = async (paramData) => {
  const { nim } = paramData

  const result = await pool.query(`
    SELECT
      mp.id_periode,
      cpl.id_cpl,
      mhs.nim,
      mhs.nama,
      mk.nama_mk,
      nm.nilai_akhir
    FROM nilai_mk AS nm
    INNER JOIN mahasiswa AS mhs ON mhs.nim = nm.nim
    INNER JOIN mk_periode AS mp ON mp.id_mk_periode = nm.id_mk_periode
    INNER JOIN mk ON mk.kode_mk = mp.kode_mk
    INNER JOIN cpmk_mk AS cmk ON cmk.id_mk = mk.kode_mk
    INNER JOIN cpmk ON cpmk.id_cpmk = cmk.id_cpmk
    INNER JOIN cpl ON cpl.id_cpl = cpmk.id_cpl
    WHERE 
      nm.nim = $1
    ORDER BY cpl.id_cpl ASC
  `, [nim])

  return result.rows
}

const getMahasiswaPetaNilai = async (paramData) => {
  const { nim } = paramData

  const result = await pool.query('SELECT * FROM get_nilai_cpl_by_nim($1)', [nim])

  return result.rows
}

const findByNim = async (paramData) => {
  const { nim } = paramData

  const result = await pool.query('SELECT * FROM mahasiswa WHERE nim = $1', [nim])

  return result.rows.length > 0 ? result.rows[0] : null
}

const create = async (mahasiswaData) => {
  const { nim, nama } = mahasiswaData

  const query = `
    INSERT INTO mahasiswa (nim, nama) 
    VALUES ($1, $2) 
    RETURNING *
  `

  const result = await pool.query(query, [nim, nama])

  return result.rows[0]
}

const update = async (paramData, mahasiswaData) => {
  const { nim } = paramData
  const { nama } = mahasiswaData

  const query = `
    UPDATE mahasiswa 
    SET nama = $1 
    WHERE nim = $2 
    RETURNING *
  `

  const result = await pool.query(query, [nama, nim])

  return result.rows.length > 0 ? result.rows[0] : null
}

const deleteByNim = async (paramData) => {
  const { nim } = paramData

  const query = 'DELETE FROM mahasiswa WHERE nim = $1 RETURNING nim'
  const result = await pool.query(query, [nim])

  return result.rows.length > 0 ? result.rows[0] : null
}

module.exports = {
  findAll,
  findByNim,
  create,
  update,
  deleteByNim,
  getMahasiswaCplGradesInPeriode,
  getMahasiswaAllCplGrades,
  getMahasiswaPetaNilai,
}
