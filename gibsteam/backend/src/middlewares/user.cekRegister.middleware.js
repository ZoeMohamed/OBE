const validateRegistration = (req, res, next) => {
  const { nip, nama, password } = req.body

  if (!nip || !nama || !password) {
    return res.status(400).json({
      message: 'NIP, nama, and password are required.',
    })
  }

  if (!/^\d{18,19}$/.test(nip)) {
    return res.status(400).json({
      message: 'NIP must be 18 or 19 digits.',
    })
  }

  if (nama.trim().length === 0) {
    return res.status(400).json({
      message: 'Nama cannot be empty.',
    })
  }

  if (nama.length > 50) {
    return res.status(400).json({
      message: 'Nama cannot exceed 50 characters.',
    })
  }

  if (password.length < 6) {
    return res.status(400).json({
      message: 'Password must be at least 6 characters long.',
    })
  }

  next()
}

const validateLogin = (req, res, next) => {
  const { nip, password } = req.body

  if (!nip || !password) {
    return res.status(400).json({
      message: 'NIP and password are required.',
    })
  }

  if (!/^\d{18,19}$/.test(nip)) {
    return res.status(400).json({
      message: 'NIP must be 18 or 19 digits.',
    })
  }

  next()
}

module.exports = {
  validateRegistration,
  validateLogin,
}
