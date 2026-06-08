import React from 'react'
import { lazy } from 'react'
import { RouteObject } from 'react-router-dom'
import ZTAccessGuard from './guards/ZTAccessGuard'

const Login = lazy(() => import('../pages/Login'))
const Register = lazy(() => import('../pages/Register'))
const RiskBlocked = lazy(() => import('../pages/RiskBlocked'))
const Dashboard = lazy(() => import('../pages/Dashboard'))
const AdminDashboard = lazy(() => import('../pages/AdminDashboard'))
const Sessions = lazy(() => import('../pages/Sessions'))
const Alerts = lazy(() => import('../pages/Alerts'))

const routes: RouteObject[] = [
  {
    path: '/login',
    element: (
      <React.Suspense fallback={<div>Loading...</div>}>
        <Login />
      </React.Suspense>
    )
  },
  {
    path: '/register',
    element: (
      <React.Suspense fallback={<div>Loading...</div>}>
        <Register />
      </React.Suspense>
    )
  },
  {
    path: '/risk-blocked',
    element: (
      <React.Suspense fallback={<div>Loading...</div>}>
        <RiskBlocked />
      </React.Suspense>
    )
  },
  {
    path: '/dashboard',
    element: (
      <ZTAccessGuard>
        <React.Suspense fallback={<div>Loading...</div>}>
          <Dashboard />
        </React.Suspense>
      </ZTAccessGuard>
    )
  },
  {
    path: '/admin-dashboard',
    element: (
      <ZTAccessGuard>
        <React.Suspense fallback={<div>Loading...</div>}>
          <AdminDashboard />
        </React.Suspense>
      </ZTAccessGuard>
    )
  },
  {
    path: '/sessions',
    element: (
      <ZTAccessGuard>
        <React.Suspense fallback={<div>Loading...</div>}>
          <Sessions />
        </React.Suspense>
      </ZTAccessGuard>
    )
  },
  {
    path: '/alerts',
    element: (
      <ZTAccessGuard>
        <React.Suspense fallback={<div>Loading...</div>}>
          <Alerts />
        </React.Suspense>
      </ZTAccessGuard>
    )
  }
]

export default routes
