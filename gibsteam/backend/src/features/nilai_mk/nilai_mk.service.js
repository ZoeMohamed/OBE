const nilaiMkModel = require('./nilai_mk.model')
const nilaiCpmkModel = require('../nilai_cpmk/nilai_cpmk.model')
const mahasiswaModel = require('../mahasiswa/mahasiswa.model')
const mkPeriodeModel = require('../mk_periode/mk_periode.model')
const cpmkMkModel = require('../cpmk_mk/cpmk_mk.model')
const bobotCpmkModel = require('../bobot_cpmk/bobot_cpmk.model')
const ApiError = require('../../../utils/ApiError')
const pool = require('../../../utils/config/database')

// Bagi nilai_akhir ke tiap CPMK sesuai weights, dijamin Σ nilai === nilai_akhir.
// Pakai metode largest-remainder (Hamilton) dalam satuan sen agar tidak ada error pembulatan.
const distributeNilai = (nilaiAkhir, weights) => {
  const totalWeight = weights.reduce((a, b) => a + b, 0)
  const targetCents = Math.round(nilaiAkhir * 100)
  const exact = weights.map((w) => (targetCents * w) / totalWeight)
  const cents = exact.map((c) => Math.floor(c))
  const sisaCents = targetCents - cents.reduce((a, b) => a + b, 0)

  exact
    .map((c, i) => ({ i, frac: c - Math.floor(c) }))
    .sort((a, b) => b.frac - a.frac)
    .slice(0, sisaCents)
    .forEach(({ i }) => { cents[i] += 1 })

  return cents.map((c) => c / 100)
}

const getAllNilaiMk = async (queryData) => {
  if (queryData.nim) {
    return nilaiMkModel.findByNim(queryData)
  }

  if (queryData.id_mk_periode) {
    return nilaiMkModel.findByMkPeriodeId(queryData)
  }

  return nilaiMkModel.findAll()
}

const getNilaiMkById = async (paramData) => {
  const nilaiMk = await nilaiMkModel.findById(paramData)

  if (!nilaiMk) {
    throw new ApiError(404, 'Nilai MK not found.')
  }

  return nilaiMk
}

const autoGenerateNilaiCpmk = async (nim, id_mk_periode, nilai_akhir, client) => {
  const mkPeriode = await mkPeriodeModel.findById({ id_mk_periode })

  if (!mkPeriode || !mkPeriode.kode_mk) {
    throw new ApiError(500, 'Unable to retrieve kode_mk from MK Periode.')
  }

  const { kode_mk } = mkPeriode

  const cpmkList = await cpmkMkModel.findByMkId(kode_mk)

  if (!cpmkList || cpmkList.length === 0) {
    throw new ApiError(400, `MK with code ${kode_mk} has no associated CPMKs. Please map CPMKs first.`)
  }

  const bobotRows = await bobotCpmkModel.findByMkPeriodeId({ id_mk_periode })
  const bobotMap = new Map(bobotRows.map(b => [b.id_cpmk, parseFloat(b.bobot_persen)]))
  const withBobot = cpmkList.filter(c => bobotMap.has(c.id_cpmk))

  let mode
  let weights
  let totalBobot = null

  if (withBobot.length === 0) {
    // Tidak ada satu pun bobot → fallback bagi rata (backward compatible)
    mode = 'equal'
    weights = cpmkList.map(() => 1)
  } else if (withBobot.length === cpmkList.length) {
    // Semua CPMK berbobot → distribusi ternormalisasi
    mode = 'weighted'
    weights = cpmkList.map(c => bobotMap.get(c.id_cpmk))
    totalBobot = weights.reduce((a, b) => a + b, 0)
  } else {
    const missing = cpmkList.filter(c => !bobotMap.has(c.id_cpmk)).map(c => c.id_cpmk)

    throw new ApiError(
      400,
      `Bobot CPMK belum lengkap untuk periode ini. CPMK tanpa bobot: ${missing.join(', ')}. ` +
        'Lengkapi semua bobot atau kosongkan seluruhnya.',
    )
  }

  const nilaiList = distributeNilai(nilai_akhir, weights)

  await nilaiCpmkModel.deleteByNimAndMkPeriode(nim, id_mk_periode, client)

  const nilaiCpmkData = cpmkList.map((cpmk, i) => ({
    nim,
    id_mk_periode,
    id_cpmk: cpmk.id_cpmk,
    nilai: nilaiList[i],
  }))

  await nilaiCpmkModel.bulkCreate(nilaiCpmkData, client)

  return {
    total_cpmk: cpmkList.length,
    mode,
    total_bobot: totalBobot,
    distribusi: cpmkList.map((c, i) => ({
      id_cpmk: c.id_cpmk,
      bobot_persen: mode === 'weighted' ? weights[i] : null,
      nilai: nilaiList[i],
    })),
  }
}

const createNilaiMk = async (nilaiMkData) => {
  const { nim, id_mk_periode, nilai_akhir } = nilaiMkData

  if (nilai_akhir <= 0) {
    throw new ApiError(400, 'Nilai akhir must be greater than 0.')
  }

  const mahasiswa = await mahasiswaModel.findByNim({ nim })

  if (!mahasiswa) {
    throw new ApiError(404, `Mahasiswa with NIM ${nim} not found.`)
  }

  const mkPeriode = await mkPeriodeModel.findById({ id_mk_periode })

  if (!mkPeriode) {
    throw new ApiError(404, `MK Periode with id ${id_mk_periode} not found.`)
  }

  const existingNilaiMk = await nilaiMkModel.findById({ nim, id_mk_periode })

  if (existingNilaiMk) {
    throw new ApiError(409, 'Nilai MK for this Mahasiswa and MK Periode already exists.')
  }

  const client = await pool.connect()

  try {
    await client.query('BEGIN')

    const cpmkInfo = await autoGenerateNilaiCpmk(nim, id_mk_periode, nilai_akhir, client)

    const nilaiMk = await nilaiMkModel.create(nilaiMkData, client)

    await client.query('COMMIT')

    return {
      nilai_mk: nilaiMk,
      auto_generated_cpmk: cpmkInfo,
    }
  } catch (error) {
    await client.query('ROLLBACK')
    throw error
  } finally {
    client.release()
  }
}

const updateNilaiMk = async (paramData, nilaiMkData) => {
  const { nim, id_mk_periode } = paramData
  const { nilai_akhir } = nilaiMkData

  if (nilai_akhir <= 0) {
    throw new ApiError(400, 'Nilai akhir must be greater than 0.')
  }

  const existingNilaiMk = await nilaiMkModel.findById(paramData)

  if (!existingNilaiMk) {
    throw new ApiError(404, 'Nilai MK not found.')
  }

  const client = await pool.connect()

  try {
    await client.query('BEGIN')

    const cpmkInfo = await autoGenerateNilaiCpmk(nim, id_mk_periode, nilai_akhir, client)

    const updatedNilaiMk = await nilaiMkModel.update(paramData, nilaiMkData, client)

    await client.query('COMMIT')

    return {
      nilai_mk: updatedNilaiMk,
      recalculated_cpmk: cpmkInfo,
    }
  } catch (error) {
    await client.query('ROLLBACK')
    throw error
  } finally {
    client.release()
  }
}

const deleteNilaiMk = async (paramData) => {
  const { nim, id_mk_periode } = paramData

  const existingNilaiMk = await nilaiMkModel.findById(paramData)

  if (!existingNilaiMk) {
    throw new ApiError(404, 'Nilai MK not found.')
  }

  const client = await pool.connect()

  try {
    await client.query('BEGIN')

    await nilaiCpmkModel.deleteByNimAndMkPeriode(nim, id_mk_periode, client)

    await nilaiMkModel.deleteById(paramData, client)

    await client.query('COMMIT')

    return true
  } catch (error) {
    await client.query('ROLLBACK')
    throw error
  } finally {
    client.release()
  }
}

module.exports = {
  getAllNilaiMk,
  getNilaiMkById,
  createNilaiMk,
  updateNilaiMk,
  deleteNilaiMk,
}
