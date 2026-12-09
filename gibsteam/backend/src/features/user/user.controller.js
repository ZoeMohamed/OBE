const userService = require('./user.service')

const registerUserDosen = async (req, res, next) => {
  try {
    const newUser = await userService.registerUserDosen(req.body)

    res.status(201).json({
      success: true,
      data: {
        nip: newUser.nip,
        nama: newUser.nama,
        role: newUser.role,
      },
      message: 'User registered successfully',
    })

  } catch (error) {
    next(error)
  }
}

const registerUserMahasiswa = async (req, res, next) => {
  try {
    const newUser = await userService.registerUserMahasiswa(req.body)

    res.status(201).json({
      success: true,
      data: {
        nim: newUser.nim,
        nama: newUser.nama,
        role: newUser.role,
      },
      message: 'User registered successfully',
    })

  } catch (error) {
    next(error)
  }
}

const loginUserDosen = async (req, res, next) => {
  try {
    const loginResult = await userService.loginUserDosen(req.body)

    res.status(200).json({
      message: 'Login successful.',
      user: {
        nip: loginResult.user.nip,
        nama: loginResult.user.nama,
        role: loginResult.user.role,
      },
      token: loginResult.token,
    })
  } catch (error) {
    next(error)
  }
}

const loginUserMahasiswa = async (req, res, next) => {
  try {
    const loginResult = await userService.loginUserMahasiswa(req.body)

    res.status(200).json({
      message: 'Login successful.',
      user: {
        nim: loginResult.user.nim,
        nama: loginResult.user.nama,
        role: 'Mahasiswa',
      },
      token: loginResult.token,
    })
  } catch (error) {
    next(error)
  }
}

module.exports = {
  registerUserDosen,
  registerUserMahasiswa,
  loginUserDosen,
  loginUserMahasiswa,
}
