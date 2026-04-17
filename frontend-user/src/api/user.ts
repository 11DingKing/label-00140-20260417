import http from './index'

export interface CreateUserParams {
  username: string
  password: string
  email?: string
  nickname?: string
  role?: string
}

export interface UpdateUserParams {
  nickname?: string
  email?: string
  role?: string
  status?: number
}

export const userApi = {
  listUsers: (params: { page?: number; perPage?: number; keyword?: string; role?: string; status?: number }) =>
    http.get('/users', { params }),

  getUser: (id: number) => http.get(`/users/${id}`),

  createUser: (data: CreateUserParams) => http.post('/users', data),

  updateUser: (id: number, data: UpdateUserParams) => http.put(`/users/${id}`, data),

  resetPassword: (id: number, newPassword: string) =>
    http.put(`/users/${id}/reset-password`, { newPassword }),

  deleteUser: (id: number) => http.delete(`/users/${id}`),

  getLogs: (params: { page?: number; perPage?: number; userId?: number; action?: string }) =>
    http.get('/users/logs', { params }),

  getDashboard: () => http.get('/users/dashboard'),
}
