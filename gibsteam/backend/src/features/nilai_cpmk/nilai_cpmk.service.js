const nilaiCpmkModel = require('./nilai_cpmk.model')
const mahasiswaModel = require('../mahasiswa/mahasiswa.model')
const mkPeriodeModel = require('../mk_periode/mk_periode.model')
const cpmkModel = require('../cpmk/cpmk.model')
const ApiError = require('../../../utils/ApiError')

const getAllNilaiCpmk = async (queryData) => {
  if (queryData.nim) {
    return nilaiCpmkModel.findByNim(queryData)
  }

  if (queryData.id_mk_periode) {
    return nilaiCpmkModel.findByMkPeriodeId(queryData)
  }

  if (queryData.id_cpmk) {
    return nilaiCpmkModel.findByCpmkId(queryData)
  }

  return nilaiCpmkModel.findAll()
}

const getNilaiCpmkById = async (paramData) => {
  const nilaiCpmk = await nilaiCpmkModel.findById(paramData)

  if (!nilaiCpmk) {
    throw new ApiError(404, 'Nilai CPMK not found.')
  }

  return nilaiCpmk
}

const createNilaiCpmk = async (nilaiCpmkData) => {
  const { nim, id_mk_periode, id_cpmk } = nilaiCpmkData

  const mahasiswa = await mahasiswaModel.findByNim({ nim })

  if (!mahasiswa) {
    throw new ApiError(404, `Mahasiswa with NIM ${nim} not found.`)
  }

  const mkPeriode = await mkPeriodeModel.findById({ id_mk_periode })

  if (!mkPeriode) {
    throw new ApiError(404, `MK Periode with id ${id_mk_periode} not found.`)
  }

  const cpmk = await cpmkModel.findById({ id_cpmk })

  if (!cpmk) {
    throw new ApiError(404, `CPMK with id ${id_cpmk} not found.`)
  }

  const existingNilai = await nilaiCpmkModel.findById({ nim, id_mk_periode, id_cpmk })

  if (existingNilai) {
    throw new ApiError(409, 'Nilai CPMK for this combination already exists.')
  }

  return nilaiCpmkModel.create(nilaiCpmkData)
}

const updateNilaiCpmk = async (paramData, nilaiCpmkData) => {
  const updatedNilai = await nilaiCpmkModel.update(paramData, nilaiCpmkData)

  if (!updatedNilai) {
    throw new ApiError(404, 'Nilai CPMK not found.')
  }

  return updatedNilai
}

const deleteNilaiCpmk = async (paramData) => {
  const wasDeleted = await nilaiCpmkModel.deleteById(paramData)

  if (!wasDeleted) {
    throw new ApiError(404, 'Nilai CPMK not found.')
  }

  return true
}

module.exports = {
  getAllNilaiCpmk,
  getNilaiCpmkById,
  createNilaiCpmk,
  updateNilaiCpmk,
  deleteNilaiCpmk,
}
