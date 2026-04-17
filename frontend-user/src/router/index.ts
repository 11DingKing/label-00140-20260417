import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/LoginView.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/',
      component: () => import('@/layouts/MainLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'Dashboard',
          component: () => import('@/views/DashboardView.vue'),
          meta: { title: '工作台' },
        },
        {
          path: 'detect/single',
          name: 'SingleDetection',
          component: () => import('@/views/SingleDetection.vue'),
          meta: { title: '单图检测' },
        },
        {
          path: 'detect/batch',
          name: 'BatchDetection',
          component: () => import('@/views/BatchDetection.vue'),
          meta: { title: '批量检测' },
        },
        {
          path: 'detect/video',
          name: 'VideoDetection',
          component: () => import('@/views/VideoDetection.vue'),
          meta: { title: '视频检测' },
        },
        {
          path: 'tasks',
          name: 'TaskList',
          component: () => import('@/views/TaskListView.vue'),
          meta: { title: '任务管理' },
        },
        {
          path: 'models',
          name: 'ModelManagement',
          component: () => import('@/views/ModelManagement.vue'),
          meta: { title: '模型管理', adminOnly: true },
        },
        {
          path: 'users',
          name: 'UserManagement',
          component: () => import('@/views/UserManagement.vue'),
          meta: { title: '用户管理', adminOnly: true },
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('@/views/ProfileView.vue'),
          meta: { title: '个人中心' },
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  if (to.meta.requiresAuth !== false && !token) {
    next('/login')
    return
  }
  if (to.path === '/login' && token) {
    next('/')
    return
  }
  if (to.meta.adminOnly) {
    const userInfo = JSON.parse(localStorage.getItem('user_info') || '{}')
    if (userInfo.role !== 'admin') {
      next('/')
      return
    }
  }
  next()
})

export default router
