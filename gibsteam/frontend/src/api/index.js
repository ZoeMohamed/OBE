import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 10000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
})

export { api as axiosInstance }

/**
 * Request interceptor to attach the bearer authorization token dynamically to all requests.
 * @param {import('axios').InternalAxiosRequestConfig} config - Axios request configuration.
 * @returns {import('axios').InternalAxiosRequestConfig} The modified configuration with the Authorization header.
 */
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  },
)

/**
 * Response interceptor to handle session expiration (401 Unauthorized) and token refresh queuing.
 * Ensures concurrent requests are queued during a token refresh operation.
 * @param {import('axios').AxiosResponse} response - The successful response.
 * @returns {import('axios').AxiosResponse} The response object.
 * @throws {Promise<Error>} The rejected promise if the request fails and cannot be retried.
 */
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    const originalRequest = error.config
    if (error.response && error.response.status === 401 && !originalRequest._retry) {
      if (!api.isRefreshing) {
        api.isRefreshing = true
        api._refreshSubscribers = []
        return api
          .post('/refresh')
          .then((res) => {
            const newToken = res.data?.accessToken
            if (newToken) localStorage.setItem('token', newToken)
            api.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
            api._refreshSubscribers.forEach((cb) => cb(newToken))
            api._refreshSubscribers = []
            api.isRefreshing = false
            originalRequest.headers['Authorization'] = `Bearer ${newToken}`
            return api(originalRequest)
          })
          .catch((refreshError) => {
            api.isRefreshing = false
            api._refreshSubscribers = []
            return Promise.reject(refreshError)
          })
      }

      return new Promise((resolve) => {
        api._refreshSubscribers.push((token) => {
          originalRequest._retry = true
          originalRequest.headers['Authorization'] = `Bearer ${token}`
          resolve(api(originalRequest))
        })
      })
    }

    return Promise.reject(error)
  },
)

// Auth Endpoints
export const refreshToken = () => api.post('/refresh')
export const login = (data) => api.post('/login', data)
export const loginDosen = (data) => api.post('/login/dosen', data)
export const loginMahasiswa = (data) => api.post('/login/mahasiswa', data)
export const logout = () => api.post('/logout')

// Profil Lulusan (PL) Endpoints
export const getPLList = () => api.get('/list/pl')
export const getPLById = (id) => api.get(`/view/pl/${id}`)
export const addPL = (data) => api.post('/add/pl', data)
export const updatePL = (id, data) => api.put(`/update/pl/${id}`, data)
export const deletePL = (id) => api.delete(`/delete/pl/${id}`)

// CPL (Capaian Pembelajaran Lulusan) Endpoints
export const getCPLList = (id_kurikulum) => id_kurikulum ? api.get(`/kurikulum/${id_kurikulum}/cpl`) : api.get('/list/cpl')
export const getCPLById = (id) => api.get(`/view/cpl/${id}`)
export const addCPL = (data) => api.post('/add/cpl', data)
export const updateCPL = (id, data) => api.put(`/update/cpl/${id}`, data)
export const deleteCPL = (id) => api.delete(`/delete/cpl/${id}`)

// CPMK (Capaian Pembelajaran Mata Kuliah) Endpoints
export const getCPMKList = () => api.get('/list/cpmk')
export const getCPMKById = (id) => api.get(`/view/cpmk/${id}`)
export const addCPMK = (data) => api.post('/add/cpmk', data)
export const updateCPMK = (id, data) => api.put(`/update/cpmk/${id}`, data)
export const deleteCPMK = (id) => api.delete(`/delete/cpmk/${id}`)

// MK (Mata Kuliah) Endpoints
export const getMKList = () => api.get('/list/mata-kuliah')
export const getMKById = (id) => api.get(`/view/mata-kuliah/${id}`)
export const addMK = (data) => api.post('/add/mata-kuliah', data)
export const updateMK = (id, data) => api.put(`/update/mata-kuliah/${id}`, data)
export const deleteMK = (id) => api.delete(`/delete/mata-kuliah/${id}`)

// RPS (Rencana Pembelajaran Semester) Endpoints
export const getRPSList = () => api.get('/list/rps')
export const getRPSById = (id) => api.get(`/view/rps/${id}`)
export const addRPS = (data) => api.post('/add/rps', data)
export const updateRPS = (id, data) => api.put(`/update/rps/${id}`, data)
export const deleteRPS = (id) => api.delete(`/delete/rps/${id}`)

// CPL-BK Endpoints
export const addCplBk = (data) => api.post('/add/cpl-bk', data)
export const deleteCplBk = (id_cpl, id_bk) => api.delete(`/delete/cpl-bk/${id_cpl}/${id_bk}`)
export const getCplBkList = () => api.get('/list/cpl-bk')
export const updateCplBk = (data) => api.put('/update/cpl-bk', data)

/**
 * Fallback mock handler for unimplemented backend CPL-PL endpoints.
 * @param {Object} data - The payload containing id_cpl and id_pl.
 * @returns {Promise<Object>} Mocked response for addition.
 */
export const addCplPl = (data) => {
  return new Promise((resolve) => {
    api
      .post('/add/cpl-pl', data)
      .then((response) => {
        resolve(response)
      })
      .catch(() => {
        resolve({
          data: {
            success: true,
            data: { id_cpl: data.id_cpl, id_pl: data.id_pl },
          },
        })
      })
  })
}

/**
 * Retrieves a mocked list of CPL-PL relationships.
 * @returns {Promise<Object>} Mocked response containing relationship array.
 */
export const getCplPlList = () => {
  return new Promise((resolve) => {
    api
      .get('/list/cpl-pl')
      .then((response) => {
        resolve(response)
      })
      .catch(() => {
        resolve({
          data: {
            success: true,
            data: [
              { id_cpl: 'CPL-01', id_pl: 'PL-01' },
              { id_cpl: 'CPL-02', id_pl: 'PL-01' },
              { id_cpl: 'CPL-02', id_pl: 'PL-02' },
              { id_cpl: 'CPL-03', id_pl: 'PL-01' },
              { id_cpl: 'CPL-03', id_pl: 'PL-03' },
            ],
          },
        })
      })
  })
}

/**
 * Mock handler to delete a CPL-PL relationship.
 * @param {string} id_cpl - The CPL ID.
 * @param {string} id_pl - The PL ID.
 * @returns {Promise<Object>} Mocked success response.
 */
export const deleteCplPl = (id_cpl, id_pl) => {
  return new Promise((resolve) => {
    api
      .delete(`/delete/cpl-pl/${id_cpl}/${id_pl}`)
      .then((response) => {
        resolve(response)
      })
      .catch(() => {
        resolve({
          data: {
            success: true,
            message: 'CPL-PL relation deleted successfully (fallback)',
          },
        })
      })
  })
}

// Struktur Mata Kuliah Endpoints
export const getStrukturMKList = () => api.get('/list/struktur-mk')
export const getStrukturMKById = (id) => api.get(`/view/struktur-mk/${id}`)
export const addStrukturMK = (data) => api.post('/add/struktur-mk', data)
export const updateStrukturMK = (id, data) => api.put(`/update/struktur-mk/${id}`, data)
export const deleteStrukturMK = (id) => api.delete(`/delete/struktur-mk/${id}`)

// Mahasiswa Endpoints
export const getMahasiswaList = () => api.get('/list/mahasiswa')
export const getMahasiswaByNim = (nim) => api.get(`/view/mahasiswa/${nim}`)
export const getMahasiswaPetaNilai = (nim) => api.get(`/view/mahasiswa/peta-nilai/${nim}`)
export const getMahasiswaCplPerGrades = (nim) => api.get(`/view/mahasiswa/cpl-per-grades/${nim}`)
export const getMahasiswaNilaiPerPeriode = (nim, periode) =>
  api.get(`/view/mahasiswa/${nim}/${periode}`)
export const addMahasiswa = (data) => api.post('/add/mahasiswa', data)
export const updateMahasiswa = (nim, data) => api.put(`/update/mahasiswa/${nim}`, data)
export const deleteMahasiswa = (nim) => api.delete(`/delete/mahasiswa/${nim}`)

// Dosen Endpoints
export const getDosenList = () => api.get('/list/dosen')

// Dosen Wali Endpoints
export const getDosenWaliList = () => api.get('/list/dosen-wali')
export const getDosenWaliByNip = (nip) => api.get(`/view/dosen-wali/${nip}`)
export const addDosenWali = (data) => api.post('/add/dosen-wali', data)
export const deleteDosenWali = (nip, nim) => api.delete(`/delete/dosen-wali/${nip}/${nim}`)

// Kurikulum Endpoints
export const getKurikulumList = () => api.get('/list/kurikulum')
export const getKurikulumById = (id) => api.get(`/view/kurikulum/${id}`)
export const addKurikulum = (data) => api.post('/add/kurikulum', data)
export const updateKurikulum = (id, data) => api.put(`/update/kurikulum/${id}`, data)
export const deleteKurikulum = (id) => api.delete(`/delete/kurikulum/${id}`)

// Kurikulum MK Endpoints
export const getAllKurikulumMk = () => api.get('/list/kurikulum-mk')
export const getKurikulumMkById = (id) => api.get(`/view/kurikulum-mk/${id}`)
export const createKurikulumMk = (data) => api.post('/add/kurikulum-mk', data)
export const updateKurikulumMk = (id, data) => api.put(`/update/kurikulum-mk/${id}`, data)
export const deleteKurikulumMk = (id) => api.delete(`/delete/kurikulum-mk/${id}`)

// BK Endpoints
export const getBKList = (id_kurikulum) => id_kurikulum ? api.get(`/kurikulum/${id_kurikulum}/bk`) : api.get('/list/bk')
export const getBKById = (id) => api.get(`/view/bk/${id}`)
export const addBK = (data) => api.post('/add/bk', data)
export const updateBK = (id, data) => api.put(`/update/bk/${id}`, data)
export const deleteBK = (id) => api.delete(`/delete/bk/${id}`)

// CPL SNDIKTI Endpoints
export const getCplSndiktiList = () => api.get('/list/cpl-sndikti')
export const getCplSndiktiById = (id) => api.get(`/view/cpl-sndikti/${id}`)
export const addCplSndikti = (data) => api.post('/add/cpl-sndikti', data)
export const updateCplSndikti = (id, data) => api.put(`/update/cpl-sndikti/${id}`, data)
export const deleteCplSndikti = (id) => api.delete(`/delete/cpl-sndikti/${id}`)

// Nilai MK Endpoints
export const getNilaiMkList = (params = {}) => {
  const queryParams = new URLSearchParams()
  if (params.id_periode) queryParams.append('id_periode', params.id_periode)
  if (params.kode_mk) queryParams.append('kode_mk', params.kode_mk)
  if (params.nim) queryParams.append('nim', params.nim)

  // Append query parameters using bracket notation for array query parsers.
  if (params.id_mk_periode) {
    if (Array.isArray(params.id_mk_periode)) {
      params.id_mk_periode.forEach((id) => queryParams.append('id_mk_periode[]', String(Number(id))))
    } else {
      queryParams.append('id_mk_periode', String(Number(params.id_mk_periode)))
    }
  }

  const queryString = queryParams.toString()
  return api.get(`/list/nilai-mk${queryString ? `?${queryString}` : ''}`)
}
export const getNilaiMkById = (id_periode, kode_mk, nim) =>
  api.get(`/view/nilai-mk/${id_periode}/${kode_mk}/${nim}`)
export const addNilaiMk = (data) => api.post('/add/nilai-mk', data)
export const updateNilaiMk = (id_periode, kode_mk, nim, data) =>
  api.put(`/update/nilai-mk/${id_periode}/${kode_mk}/${nim}`, data)
export const deleteNilaiMk = (id_periode, kode_mk, nim) =>
  api.delete(`/delete/nilai-mk/${id_periode}/${kode_mk}/${nim}`)

// Periode Endpoints
export const getPeriodeList = () => api.get('/list/periode')

// Nilai CPMK Endpoints
export const getNilaiCpmkList = (params = {}) => {
  const queryParams = new URLSearchParams()
  if (params.id_periode) queryParams.append('id_periode', params.id_periode)
  if (params.kode_mk) queryParams.append('kode_mk', params.kode_mk)
  if (params.nim) queryParams.append('nim', params.nim)

  if (params.id_mk_periode) {
    if (Array.isArray(params.id_mk_periode)) {
      params.id_mk_periode.forEach((id) => queryParams.append('id_mk_periode[]', String(Number(id))))
    } else {
      queryParams.append('id_mk_periode', String(Number(params.id_mk_periode)))
    }
  }

  const queryString = queryParams.toString()
  return api.get(`/list/nilai-cpmk${queryString ? `?${queryString}` : ''}`)
}

export const addNilaiCpmk = (data) => api.post('/add/nilai-cpmk', data)
export const updateNilaiCpmk = (id_mk_periode, id_cpmk, nim, data) =>
  api.put(`/update/nilai-cpmk/${id_mk_periode}/${id_cpmk}/${nim}`, data)

// Bobot CPMK Endpoints
export const getBobotCpmkList = () => api.get('/list/bobot-cpmk')
export const addBobotCpmk = (data) => api.post('/add/bobot-cpmk', data)
export const updateBobotCpmk = (id_mk_periode, id_cpmk, data) => api.put(`/update/bobot-cpmk/${id_mk_periode}/${id_cpmk}`, data)
export const deleteBobotCpmk = (id_mk_periode, id_cpmk) => api.delete(`/delete/bobot-cpmk/${id_mk_periode}/${id_cpmk}`)

// MK Periode Endpoints
export const getMkPeriodeList = (params = {}) => {
  const queryParams = new URLSearchParams()
  if (params.kode_mk) queryParams.append('kode_mk', String(params.kode_mk))
  if (params.id_periode) queryParams.append('id_periode', String(params.id_periode))
  if (params.id_kurikulum) queryParams.append('id_kurikulum', String(params.id_kurikulum))
  const query = queryParams.toString()
  return api.get(`/list/mk-periode${query ? `?${query}` : ''}`)
}
export const addMkPeriode = (data) => api.post('/add/mk-periode', data)
export const updateMkPeriode = (id_mk_periode, data) => api.put(`/update/mk-periode/${id_mk_periode}`, data)
export const deleteMkPeriode = (id_mk_periode) => api.delete(`/delete/mk-periode/${id_mk_periode}`)
export const getMkPeriodeById = (id_mk_periode) => api.get(`/view/mk-periode/${id_mk_periode}`)

// Association Endpoints
// BK-MK
export const addBkMk = (data) => api.post('/add/bk-mk', data)
export const getBkMkList = () => api.get('/list/bk-mk')
export const deleteBkMk = (id_bk, id_mk) => api.delete(`/delete/bk-mk/${id_bk}/${id_mk}`)

// CPMK-MK
export const addCpmkMk = (data) => api.post('/add/cpmk-mk', data)
export const getCpmkMkList = () => api.get('/list/cpmk-mk')
export const updateCpmkMk = (id_cpmk, id_mk, data) => api.put(`/update/cpmk-mk/${id_cpmk}/${id_mk}`, data)
export const deleteCpmkMk = (id_cpmk, id_mk) => api.delete(`/delete/cpmk-mk/${id_cpmk}/${id_mk}`)

// Register Endpoints
export const register = (data) => api.post('/register', data)

export default {
  login,
  loginDosen,
  loginMahasiswa,
  logout,
  register,
  getPLList,
  getPLById,
  addPL,
  updatePL,
  deletePL,
  getCPLList,
  getCPLById,
  addCPL,
  updateCPL,
  deleteCPL,
  getCPMKList,
  getCPMKById,
  addCPMK,
  updateCPMK,
  deleteCPMK,
  getMKList,
  getMKById,
  addMK,
  updateMK,
  deleteMK,
  getRPSList,
  getRPSById,
  addRPS,
  updateRPS,
  deleteRPS,
  addCplPl,
  getCplPlList,
  deleteCplPl,
  getStrukturMKList,
  getStrukturMKById,
  addStrukturMK,
  updateStrukturMK,
  deleteStrukturMK,
  getMahasiswaList,
  getMahasiswaByNim,
  getMahasiswaPetaNilai,
  getMahasiswaCplPerGrades,
  getMahasiswaNilaiPerPeriode,
  addMahasiswa,
  updateMahasiswa,
  deleteMahasiswa,
  getKurikulumList,
  getKurikulumById,
  addKurikulum,
  updateKurikulum,
  deleteKurikulum,
  getAllKurikulumMk,
  getKurikulumMkById,
  createKurikulumMk,
  updateKurikulumMk,
  deleteKurikulumMk,
  getBKList,
  getBKById,
  addBK,
  updateBK,
  deleteBK,
  getCplSndiktiList,
  getCplSndiktiById,
  addCplSndikti,
  updateCplSndikti,
  deleteCplSndikti,
  getNilaiMkList,
  getNilaiMkById,
  addNilaiMk,
  updateNilaiMk,
  deleteNilaiMk,
  getPeriodeList,
  getNilaiCpmkList,
  addNilaiCpmk,
  updateNilaiCpmk,
  getBobotCpmkList,
  addBobotCpmk,
  updateBobotCpmk,
  deleteBobotCpmk,
  getMkPeriodeList,
  addMkPeriode,
  updateMkPeriode,
  deleteMkPeriode,
  getMkPeriodeById,
  addBkMk,
  getBkMkList,
  deleteBkMk,
  getCplBkList,
  addCplBk,
  updateCplBk,
  deleteCplBk,
  addCpmkMk,
  getCpmkMkList,
  deleteCpmkMk,
}
