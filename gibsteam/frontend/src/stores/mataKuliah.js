import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getMKList, getMKById, addMK, updateMK, deleteMK } from '@/api'

export const useMKStore = defineStore('mataKuliah', () => {
  const mataKuliahList = ref([])
  const currentMK = ref(null)
  const isLoading = ref(false)
  const error = ref(null)

  const normalizeMK = (mk = {}) => ({
    kode_mk: mk.kode_mk || mk.kode || mk.id || '',
    nama_mk: mk.nama_mk || mk.nama || mk.name || '',
    deskripsi: mk.deskripsi || '-',
  })

  const normalizeMKPayload = (mkData = {}) => ({
    kode_mk: String(mkData.kode_mk || mkData.kode || '').trim(),
    nama_mk: String(mkData.nama_mk || mkData.nama || '').trim(),
    deskripsi: String(mkData.deskripsi || '').trim() || '-',
  })

  /**
   * Fetches the complete list of subjects.
   */
  async function fetchAllMK() {
    isLoading.value = true
    error.value = null

    try {
      const response = await getMKList()
      const payload = response?.data?.data ?? response?.data
      if (Array.isArray(payload)) {
        mataKuliahList.value = payload.map(normalizeMK)
      } else {
        // Handle unexpected format, use fallback data
        useFallbackData()
      }

    } catch (err) {
      error.value = 'Gagal memuat data Mata Kuliah'
      useFallbackData()
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Populates the store with fallback subject data.
   */
  function useFallbackData() {
    mataKuliahList.value = [
      normalizeMK({ kode_mk: 'MKE401', nama_mk: 'Sistem Informasi Manajemen', deskripsi: '-' }),
      normalizeMK({
        kode_mk: 'IF2110',
        nama_mk: 'Algoritma dan Pemrograman',
        deskripsi: 'Mata kuliah tentang dasar-dasar algoritma dan pemrograman',
      }),
      normalizeMK({
        kode_mk: 'IF2120',
        nama_mk: 'Struktur Data',
        deskripsi: 'Mata kuliah tentang struktur data dan implementasinya',
      }),
      normalizeMK({
        kode_mk: 'IF2130',
        nama_mk: 'Sistem Basis Data',
        deskripsi: 'Mata kuliah tentang desain dan implementasi basis data',
      }),
      normalizeMK({
        kode_mk: 'IF2140',
        nama_mk: 'Rekayasa Perangkat Lunak',
        deskripsi: 'Mata kuliah tentang metodologi pengembangan perangkat lunak',
      }),
    ]
  }

  /**
   * Fetches the details of a specific subject by its ID.
   * @param {string|number} id - Subject identifier.
   * @returns {Promise<Object|null>} The subject data, or null if fetch fails.
   */
  async function fetchMKById(id) {
    isLoading.value = true
    error.value = null

    try {
      const response = await getMKById(id)
      const payload = response?.data?.data ?? response?.data
      currentMK.value = normalizeMK(payload)
      return currentMK.value
    } catch (err) {
      error.value = 'Gagal memuat detail Mata Kuliah'
      return null
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Creates a new subject.
   * @param {Object} mkData - Payload for the new subject.
   * @returns {Promise<Object|null>} Response data on success, or null on failure.
   */
  async function createMK(mkData) {
    isLoading.value = true
    error.value = null

    try {
      const apiData = normalizeMKPayload(mkData)
      const response = await addMK(apiData)

      // Refresh list after adding
      await fetchAllMK()

      // Return the success response
      return response?.data || { success: true }
    } catch (err) {
      error.value = 'Gagal menambahkan Mata Kuliah: ' + (err.response?.data?.message || err.message)

      // Add to local list if in development/offline mode
      if (import.meta.env.DEV) {
        const newMk = normalizeMK(mkData)
        mataKuliahList.value.push(newMk)
        return { success: true, data: newMk }
      }

      return null
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Updates an existing subject.
   * @param {string|number} id - Subject identifier.
   * @param {Object} mkData - Updated payload for the subject.
   * @returns {Promise<Object|null>} Response data on success, or null on failure.
   */
  async function editMK(id, mkData) {
    isLoading.value = true
    error.value = null

    try {
      const apiData = normalizeMKPayload({ ...mkData, kode_mk: id })
      const response = await updateMK(id, apiData)
      // Refresh list after updating
      await fetchAllMK()
      return response.data
    } catch (err) {
      error.value = 'Gagal memperbarui Mata Kuliah'

      // Update local list if in development/offline mode
      if (import.meta.env.DEV) {
        const index = mataKuliahList.value.findIndex((item) => item.kode_mk === id)
        if (index !== -1) {
          mataKuliahList.value[index] = normalizeMK({ ...mataKuliahList.value[index], ...mkData })
          return { success: true, data: mataKuliahList.value[index] }
        }
      }

      return null
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Deletes a subject.
   * @param {string|number} id - Subject identifier.
   * @returns {Promise<{success: boolean, error?: string}>} Deletion result.
   */
  async function removeMK(id) {
    isLoading.value = true
    error.value = null

    try {
      await deleteMK(id)
      // Remove from local list
      mataKuliahList.value = mataKuliahList.value.filter((mk) => mk.kode_mk !== id)
      return { success: true }
    } catch (err) {
      error.value = 'Gagal menghapus Mata Kuliah'

      // Still remove from local list if in development/offline mode
      if (import.meta.env.DEV) {
        mataKuliahList.value = mataKuliahList.value.filter((mk) => mk.kode_mk !== id)
        return { success: true }
      }

      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Retrieves a subject by its code from the local store.
   * @param {string} kodeMK - Subject code.
   * @returns {Object|null} The subject object, or null if not found.
   */
  function getMKByKode(kodeMK) {
    if (!kodeMK) return null
    return mataKuliahList.value.find(
      (mk) =>
        // Handle different API response formats
        (mk.kode_mk && mk.kode_mk === kodeMK) || // New format
        (mk.kode && mk.kode === kodeMK) || // Old format
        (mk.id && mk.id === kodeMK), // Fallback to id
    )
  }

  /**
   * Retrieves the name of a subject given its code.
   * @param {string} kodeMK - Subject code.
   * @returns {string} The subject's name, or the code if the subject is not found.
   */
  function getMataKuliahNama(kodeMK) {
    const mk = getMKByKode(kodeMK)
    if (!mk) return kodeMK // Return kode if not found
    return mk.nama_mk || mk.nama || `${kodeMK}` // Handle different formats
  }

  return {
    mataKuliahList,
    currentMK,
    isLoading,
    error,
    fetchAllMK,
    fetchMKById,
    createMK,
    editMK,
    removeMK,
    getMKByKode,
    getMataKuliahNama,
  }
})
