const kurikulumService = require('./kurikulum.service')

const getAllKurikulum = async (req, res, next) => {
  try {
    const data = await kurikulumService.getAllKurikulum()

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getKurikulumById = async (req, res, next) => {
  try {
    const data = await kurikulumService.getKurikulumById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createKurikulum = async (req, res, next) => {
  try {
    const data = await kurikulumService.createKurikulum(req.body)

    res.status(201).json({ success: true, message: 'Kurikulum created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateKurikulum = async (req, res, next) => {
  try {
    const data = await kurikulumService.updateKurikulum(req.params, req.body)

    res.status(200).json({ success: true, message: 'Kurikulum updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteKurikulum = async (req, res, next) => {
  try {
    await kurikulumService.deleteKurikulum(req.params)
    res.status(200).json({ success: true, message: 'Kurikulum deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllKurikulum,
  getKurikulumById,
  createKurikulum,
  updateKurikulum,
  deleteKurikulum,
}
