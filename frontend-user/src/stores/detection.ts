import { defineStore } from 'pinia'
import { ref } from 'vue'
import { detectionApi } from '@/api/detection'

export const useDetectionStore = defineStore('detection', () => {
  const statistics = ref<any>(null)
  const recentResults = ref<any[]>([])
  const loading = ref(false)

  async function fetchStatistics() {
    const res: any = await detectionApi.getStatistics()
    if (res.code === 200) {
      statistics.value = res.data
    }
    return res
  }

  async function fetchRecentResults(page = 1, perPage = 10) {
    const res: any = await detectionApi.listResults({ page, perPage })
    if (res.code === 200) {
      recentResults.value = res.data.list
    }
    return res
  }

  return {
    statistics,
    recentResults,
    loading,
    fetchStatistics,
    fetchRecentResults,
  }
})
