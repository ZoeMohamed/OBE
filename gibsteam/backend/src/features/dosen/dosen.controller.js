const dosenService = require('./dosen.service')

const getAllDosen = async (req, res, next) => {
  try {
    const data = await dosenService.getAllDosen()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllDosen,
}
