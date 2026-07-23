import request from './request'

// 认证
export const login = (data) => request.post('/auth/login', data)

// 仪表盘
export const getDashboardStats = () => request.get('/dashboard/stats')

// 用户管理
export const getUsers = (params) => request.get('/users', { params })
export const addUser = (data) => request.post('/users', data)
export const updateUser = (id, data) => request.put(`/users/${id}`, data)
export const deleteUser = (id) => request.delete(`/users/${id}`)

// 班级管理
export const getClasses = (params) => request.get('/classes', { params })
export const getAllClasses = () => request.get('/classes/all')
export const addClass = (data) => request.post('/classes', data)
export const updateClass = (id, data) => request.put(`/classes/${id}`, data)
export const deleteClass = (id) => request.delete(`/classes/${id}`)

// 学生管理
export const getStudents = (params) => request.get('/students', { params })
export const addStudent = (data) => request.post('/students', data)
export const updateStudent = (id, data) => request.put(`/students/${id}`, data)
export const deleteStudent = (id) => request.delete(`/students/${id}`)
export const importStudents = (formData) => request.post('/students/import', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
export const exportStudents = () => request.get('/students/export', { responseType: 'blob' })

// 成绩管理
export const getScores = (params) => request.get('/scores', { params })
export const addScore = (data) => request.post('/scores', data)
export const updateScore = (id, data) => request.put(`/scores/${id}`, data)
export const deleteScore = (id) => request.delete(`/scores/${id}`)
export const getScoreAnalysis = (course_id) => request.get('/scores/analysis', { params: { course_id } })
export const getScoreRanking = (course_id) => request.get('/scores/ranking', { params: { course_id } })

// 公告管理
export const getNotices = (params) => request.get('/notices', { params })
export const getNotice = (id) => request.get(`/notices/${id}`)
export const addNotice = (data) => request.post('/notices', data)
export const updateNotice = (id, data) => request.put(`/notices/${id}`, data)
export const deleteNotice = (id) => request.delete(`/notices/${id}`)

// 个人中心
export const getProfile = () => request.get('/profile/info')
export const updateProfile = (data) => request.put('/profile/info', data)
export const changePassword = (data) => request.put('/profile/password', data)
