const nilaiMkService = require('./nilai_mk.service')

const getAllNilaiMk = async (req, res, next) => {
  try {
    const data = await nilaiMkService.getAllNilaiMk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getNilaiMkById = async (req, res, next) => {
  try {
    const data = await nilaiMkService.getNilaiMkById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createNilaiMk = async (req, res, next) => {
  try {
    const data = await nilaiMkService.createNilaiMk(req.body)

    res.status(201).json({
      success: true,
      message: 'Nilai MK created successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const updateNilaiMk = async (req, res, next) => {
  try {
    const data = await nilaiMkService.updateNilaiMk(req.params, req.body)

    res.status(200).json({
      success: true,
      message: 'Nilai MK updated successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const deleteNilaiMk = async (req, res, next) => {
  try {
    await nilaiMkService.deleteNilaiMk(req.params)

    res.status(200).json({
      success: true,
      message: 'Nilai MK deleted successfully.',
    })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllNilaiMk,
  getNilaiMkById,
  createNilaiMk,
  updateNilaiMk,
  deleteNilaiMk,
}
