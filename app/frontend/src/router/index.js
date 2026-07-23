import { createRouter, createWebHistory } from 'vue-router'

const routes = [
    {
        path: '/login',
        component: () => import('../views/Login.vue')
    },
    {
        path: '/',
        component: () => import('../views/Layout.vue'),
        redirect: '/dashboard',
        children: [
            {
                path: 'dashboard',
                component: () => import('../views/Dashboard.vue')
            },
            {
                path: 'user',
                component: () => import('../views/user/UserList.vue')
            },
            {
                path: 'class',
                component: () => import('../views/class/ClassList.vue')
            },
            {
                path: 'student',
                component: () => import('../views/student/StudentList.vue')
            },
            {
                path: 'score',
                component: () => import('../views/score/ScoreList.vue')
            },
            {
                path: 'notice',
                component: () => import('../views/notice/NoticeList.vue')
            },
            {
                path: 'profile',
                component: () => import('../views/profile/Profile.vue')
            }
        ]
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

router.beforeEach((to, from, next) => {
    if (to.path === '/login') {
        next()
        return
    }
    const token = localStorage.getItem('token')
    if (!token) {
        next('/login')
    } else {
        next()
    }
})

export default router
