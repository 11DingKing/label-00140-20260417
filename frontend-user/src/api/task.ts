import http from './index'

export const taskApi = {
  listTasks: (params: { page?: number; perPage?: number; status?: string; type?: string }) =>
    http.get('/tasks', { params }),

  getTask: (id: number) => http.get(`/tasks/${id}`),

  getTaskStatus: (id: number) => http.get(`/tasks/${id}/status`),

  updatePriority: (id: number, priority: number) =>
    http.put(`/tasks/${id}/priority`, { priority }),

  cancelTask: (id: number) => http.put(`/tasks/${id}/cancel`),

  deleteTask: (id: number) => http.delete(`/tasks/${id}`),

  getStatistics: () => http.get('/tasks/statistics'),
}
