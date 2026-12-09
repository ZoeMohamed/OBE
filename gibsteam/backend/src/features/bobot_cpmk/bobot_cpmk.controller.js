const bobotCpmkService = require('./bobot_cpmk.service')

const getAllBobotCpmk = async (req, res, next) => {
  try {
    const data = await bobotCpmkService.getAllBobotCpmk(req.query)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const getBobotCpmkById = async (req, res, next) => {
  try {
    const data = await bobotCpmkService.getBobotCpmkById(req.params)

    res.status(200).json({ success: true, data })
  } catch (error) {
    next(error)
  }
}

const createBobotCpmk = async (req, res, next) => {
  try {
    const data = await bobotCpmkService.createBobotCpmk(req.body)

    res.status(201).json({
      success: true,
      message: 'Bobot CPMK created successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const updateBobotCpmk = async (req, res, next) => {
  try {
    const data = await bobotCpmkService.updateBobotCpmk(req.params, req.body)

    res.status(200).json({
      success: true,
      message: 'Bobot CPMK updated successfully.',
      data,
    })
  } catch (error) {
    next(error)
  }
}

const deleteBobotCpmk = async (req, res, next) => {
  try {
    await bobotCpmkService.deleteBobotCpmk(req.params)

    res.status(200).json({
      success: true,
      message: 'Bobot CPMK deleted successfully.',
    })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  getAllBobotCpmk,
  getBobotCpmkById,
  createBobotCpmk,
  updateBobotCpmk,
  deleteBobotCpmk,
}
