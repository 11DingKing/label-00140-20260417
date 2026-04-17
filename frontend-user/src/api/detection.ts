import http from './index'

export const detectionApi = {
  detectSingle: (formData: FormData) =>
    http.post('/detection/single', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    }),

  detectBatch: (formData: FormData) =>
    http.post('/detection/batch', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000,
    }),

  detectVideo: (formData: FormData) =>
    http.post('/detection/video', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 600000,
    }),

  listResults: (params: { page?: number; perPage?: number; type?: string }) =>
    http.get('/detection/results', { params }),

  getResult: (id: number) => http.get(`/detection/results/${id}`),

  deleteResult: (id: number) => http.delete(`/detection/results/${id}`),

  getStatistics: () => http.get('/detection/statistics'),

  downloadFile: (filepath: string) =>
    http.get(`/detection/download/${filepath}`, { responseType: 'blob' }),
}
