import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

/**
 * Composable for managing user permissions based on their role.
 * Enforces role hierarchy (admin, dosen, mahasiswa) across the application.
 */
export function usePermissions() {
  const auth = useAuthStore()

  const userRole = computed(() => auth.user?.role || null)
  const userId = computed(() => auth.user?.nim || auth.user?.nip || null)

  const isAdmin = computed(() => userRole.value === 'admin')
  const isDosen = computed(() => userRole.value === 'dosen')
  const isMahasiswa = computed(() => userRole.value === 'mahasiswa')

  /**
   * Defined permission schema mapping modules to allowed operations.
   */
  const permissions = computed(() => ({
    dashboard: {
      view: true,
    },
    kurikulum: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    profilLulusan: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    cplProdi: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    cplSndikti: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    korelasiCplPl: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    cpmk: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    bahanKajian: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    strukturMatkul: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    kurikulumMk: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    cplBk: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    cpmkMk: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    bkMk: {
      view: true,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    rps: {
      view: isAdmin.value || isDosen.value,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    mkPeriode: {
      view: isAdmin.value || isDosen.value,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    nilaiMatkul: {
      view: true,
      viewOwn: isMahasiswa.value,
      viewAll: isAdmin.value || isDosen.value,
      create: isAdmin.value || isDosen.value,
      edit: isAdmin.value || isDosen.value,
      delete: isAdmin.value,
    },
    nilaiCpmk: {
      view: isAdmin.value || isDosen.value,
      create: isAdmin.value || isDosen.value,
      edit: isAdmin.value || isDosen.value,
      delete: isAdmin.value,
    },
    bobotCpmk: {
      view: isAdmin.value || isDosen.value,
      create: isAdmin.value || isDosen.value,
      edit: isAdmin.value || isDosen.value,
      delete: isAdmin.value,
    },
    ukurCpl: {
      view: true,
      viewOwn: isMahasiswa.value,
      viewAll: isAdmin.value || isDosen.value,
      create: isAdmin.value || isDosen.value,
      edit: isAdmin.value || isDosen.value,
      delete: isAdmin.value,
    },
    mahasiswa: {
      view: true,
      viewOwn: isMahasiswa.value,
      viewAll: isAdmin.value || isDosen.value,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
    userManagement: {
      view: isAdmin.value,
      create: isAdmin.value,
      edit: isAdmin.value,
      delete: isAdmin.value,
    },
  }))

  /**
   * Evaluates if the current user has permission to perform a specific action in a module.
   * @param {string} module - The target module name.
   * @param {string} action - The action type (e.g., 'view', 'create', 'edit', 'delete').
   * @returns {boolean} True if permission is granted.
   */
  function can(module, action = 'view') {
    if (!permissions.value[module]) {
      return false
    }
    return permissions.value[module][action] || false
  }

  /**
   * Verifies if the current user can access data for a specific student identifier.
   * Admins/dosen have global access; students are restricted to their own record.
   * @param {string} nim - Student ID to check.
   * @returns {boolean} True if access is allowed.
   */
  function canAccessMahasiswaData(nim) {
    if (isAdmin.value || isDosen.value) return true
    if (isMahasiswa.value && userId.value === nim) return true
    return false
  }

  /**
   * Retrieves menu routes permitted under the current user's role.
   * @returns {Array} List of accessible menu configuration items.
   */
  function getAllowedMenuItems() {
    const allMenuItems = [
      {
        path: '/dashboard',
        name: 'Dashboard',
        icon: 'ri-dashboard-line',
        requiredRole: ['admin', 'dosen', 'mahasiswa'],
      },
      {
        path: '/kurikulum',
        name: 'Kurikulum',
        icon: 'ri-book-line',
        requiredRole: ['admin', 'dosen'],
      },
    ]

    return allMenuItems.filter(
      (item) => !item.requiredRole || item.requiredRole.includes(userRole.value),
    )
  }

  const canManageKurikulumMk = computed(() => can('kurikulumMk', 'create'))
  const canManageNilai = computed(() => isAdmin.value || isDosen.value)
  const isViewOnly = computed(() => isMahasiswa.value)

  return {
    userRole,
    userId,
    isAdmin,
    isDosen,
    isMahasiswa,
    permissions,
    can,
    canAccessMahasiswaData,
    getAllowedMenuItems,
    canManageKurikulumMk,
    canManageNilai,
    isViewOnly,
  }
}
