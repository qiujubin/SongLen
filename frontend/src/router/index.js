import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', component: () => import('../views/Home.vue') },
  { path: '/playlists/:id', component: () => import('../views/Home.vue') },
  { path: '/score/create', component: () => import('../views/Edit.vue') },
  { path: '/score/edit/:id', component: () => import('../views/Edit.vue') },
  { path: '/score/:id', component: () => import('../views/Detail.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
