import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getCPLList, getPLList, addCplPl, getCplPlList, deleteCplPl } from '@/api'

export const useCplPlStore = defineStore('cplPl', () => {
  const cplList = ref([])
  const plList = ref([])
  const cplPlRelations = ref([])
  const isLoading = ref(false)
  const error = ref(null)

  /**
   * Computed property that generates a matrix mapping CPL IDs to PL codes.
   * Useful for rendering relationship tables.
   * @returns {Object} Matrix where matrix[cpl_id][pl_code] is a boolean.
   */
  const matrixData = computed(() => {
    const matrix = {}
    cplList.value.forEach(cpl => {
      matrix[cpl.id_cpl] = {}
      plList.value.forEach(pl => {
        matrix[cpl.id_cpl][pl.kode_pl] = false
      })
    })
    
    cplPlRelations.value.forEach(relation => {
      if (matrix[relation.id_cpl]) {
        matrix[relation.id_cpl][relation.id_pl] = true
      }
    })
    
    return matrix
  })

  /**
   * Fetches all required master data for CPL, PL, and their relationships.
   */
  async function fetchAllData() {
    isLoading.value = true
    error.value = null
    
    try {
      const [cplResponse, plResponse, relationResponse] = await Promise.all([
        getCPLList(),
        getPLList(),
        getCplPlList()
      ])
      
      // Handle API response format
      if (cplResponse.data && cplResponse.data.success) {
        cplList.value = cplResponse.data.data
      } else {
        cplList.value = cplResponse.data || []
      }
      
      if (plResponse.data && plResponse.data.success) {
        plList.value = plResponse.data.data
      } else {
        plList.value = plResponse.data || []
      }
      
      if (relationResponse.data && relationResponse.data.success) {
        cplPlRelations.value = relationResponse.data.data
      } else {
        cplPlRelations.value = relationResponse.data || []
      }
    } catch (err) {
      error.value = 'Gagal memuat data korelasi CPL-PL'
      
      // Fallback data
      cplList.value = [
        { id_cpl: 'CPL-01', deskripsi: 'Bertakwa kepada Tuhan YME, menjunjung tinggi nilai kemanusiaan, etika, dan berperan aktif sebagai warga negara yang menjunjung Pancasila.' },
        { id_cpl: 'CPL-02', deskripsi: 'Mampu menerapkan konsep dasar matematika dan algoritma dalam pengembangan perangkat lunak.' },
        { id_cpl: 'CPL-03', deskripsi: 'Mampu merancang dan mengembangkan aplikasi berbasis web dengan metode yang sistematis.' }
      ]
      
      plList.value = [
        { kode_pl: 'PL-01', deskripsi: 'Software Developer' },
        { kode_pl: 'PL-02', deskripsi: 'Data Scientist' },
        { kode_pl: 'PL-03', deskripsi: 'System Analyst' }
      ]
      
      cplPlRelations.value = [
        { id_cpl: 'CPL-01', id_pl: 'PL-01' },
        { id_cpl: 'CPL-02', id_pl: 'PL-01' },
        { id_cpl: 'CPL-02', id_pl: 'PL-02' },
        { id_cpl: 'CPL-03', id_pl: 'PL-01' },
        { id_cpl: 'CPL-03', id_pl: 'PL-03' }
      ]
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Toggles the relationship between a CPL and a PL.
   * @param {string} cplId - The CPL ID.
   * @param {string} plId - The PL ID.
   * @param {boolean} isChecked - True to add the relation, false to remove it.
   * @returns {Promise<boolean>} True if the operation succeeded, false otherwise.
   */
  async function toggleRelation(cplId, plId, isChecked) {
    isLoading.value = true
    error.value = null
    
    try {
      if (isChecked) {
        await addCplPl({ id_cpl: cplId, id_pl: plId })
        cplPlRelations.value.push({ id_cpl: cplId, id_pl: plId })
      } else {
        await deleteCplPl(cplId, plId)
        cplPlRelations.value = cplPlRelations.value.filter(
          relation => !(relation.id_cpl === cplId && relation.id_pl === plId)
        )
      }
      return true
    } catch (err) {
      error.value = `Gagal ${isChecked ? 'menambahkan' : 'menghapus'} relasi CPL-PL`
      return false
    } finally {
      isLoading.value = false
    }
  }

  return {
    cplList,
    plList,
    cplPlRelations,
    matrixData,
    isLoading,
    error,
    fetchAllData,
    toggleRelation
  }
})