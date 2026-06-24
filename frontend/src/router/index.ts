import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
    },
    {
      path: '/',
      component: () => import('../components/AdminLayout.vue'),
      children: [
        { path: '', name: 'dashboard', component: () => import('../views/DashboardView.vue') },
        { path: 'skills', name: 'skills', component: () => import('../views/SkillsView.vue') },
        { path: 'errors', name: 'errors', component: () => import('../views/ErrorReportsView.vue') },
        { path: 'logs', name: 'logs', component: () => import('../views/ClientLogsView.vue') },
        { path: 'prompts', name: 'prompts', component: () => import('../views/PromptsView.vue') },
      ],
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('console_token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else {
    next()
  }
})

export default router
