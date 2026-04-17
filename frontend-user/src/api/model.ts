import http from './index'

export const modelApi = {
  listModels: () => http.get('/models'),
  getActive: () => http.get('/models/active'),
  getModel: (id: number) => http.get(`/models/${id}`),
  activateModel: (id: number) => http.put(`/models/${id}/activate`),
  downloadModel: (modelName: string) => http.post('/models/download', { modelName }),
  deleteModel: (id: number) => http.delete(`/models/${id}`),
  getPerformance: () => http.get('/models/performance'),
}
