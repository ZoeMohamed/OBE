const nilaiCpmkService = require('./nilai_cpmk.service')

const getAllNilaiCpmk = async (req, res, next) => {
  try {
    const data = await nilaiCpmkService.getAllNilaiCpmk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getNilaiCpmkById = async (req, res, next) => {
  try {
    const data = await nilaiCpmkService.getNilaiCpmkById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createNilaiCpmk = async (req, res, next) => {
  try {
    const data = await nilaiCpmkService.createNilaiCpmk(req.body)

    res.status(201).json({
      success: true,
      message: 'Nilai CPMK created successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const updateNilaiCpmk = async (req, res, next) => {
  try {
    const data = await nilaiCpmkService.updateNilaiCpmk(req.params, req.body)

    res.status(200).json({
      success: true,
      message: 'Nilai CPMK updated successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const deleteNilaiCpmk = async (req, res, next) => {
  try {
    await nilaiCpmkService.deleteNilaiCpmk(req.params)

    res.status(200).json({
      success: true,
      message: 'Nilai CPMK deleted successfully.',
    })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllNilaiCpmk,
  getNilaiCpmkById,
  createNilaiCpmk,
  updateNilaiCpmk,
  deleteNilaiCpmk,
}
