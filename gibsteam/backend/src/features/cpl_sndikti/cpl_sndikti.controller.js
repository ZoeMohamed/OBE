const cplSndiktiService = require('./cpl_sndikti.service')

const getAllCplSndikti = async (req, res, next) => {
  try {
    const data = await cplSndiktiService.getAllCplSndikti(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getCplSndiktiById = async (req, res, next) => {
  try {
    const data = await cplSndiktiService.getCplSndiktiById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createCplSndikti = async (req, res, next) => {
  try {
    const data = await cplSndiktiService.createCplSndikti(req.body)

    res.status(201).json({ success: true, message: 'CPL SNDIKTI created successfully.', data })
  } catch (error) {
    next(error)
  }
}

const updateCplSndikti = async (req, res, next) => {
  try {
    const data = await cplSndiktiService.updateCplSndikti(req.params, req.body)

    res.status(200).json({ success: true, message: 'CPL SNDIKTI updated successfully.', data })
  } catch (error) {
    next(error)
  }
}

const deleteCplSndikti = async (req, res, next) => {
  try {
    await cplSndiktiService.deleteCplSndikti(req.params)
    res.status(200).json({ success: true, message: 'CPL SNDIKTI deleted successfully.' })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllCplSndikti,
  getCplSndiktiById,
  createCplSndikti,
  updateCplSndikti,
  deleteCplSndikti,
}
