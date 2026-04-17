import http from './index'

export interface LoginParams {
  username: string
  password: string
}

export interface RegisterParams {
  username: string
  password: string
  email?: string
  nickname?: string
}

export interface ProfileUpdateParams {
  nickname?: string
  email?: string
  avatar?: string
}

export interface ChangePasswordParams {
  oldPassword: string
  newPassword: string
}

export const authApi = {
  login: (data: LoginParams) => http.post('/auth/login', data),
  register: (data: RegisterParams) => http.post('/auth/register', data),
  refresh: () => http.post('/auth/refresh'),
  getProfile: () => http.get('/auth/profile'),
  updateProfile: (data: ProfileUpdateParams) => http.put('/auth/profile', data),
  changePassword: (data: ChangePasswordParams) => http.put('/auth/change-password', data),
}
