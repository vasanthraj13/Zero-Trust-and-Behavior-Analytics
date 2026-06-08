import React from 'react'
import { Routes, Route, Navigate, RouteObject } from 'react-router-dom'
import routes from './routes'
import Navbar from '../components/Navbar'

export default function App() {
  return (
    <div>
      <Navbar />
      <div className="container">
        <Routes>
          {routes.map((r: RouteObject) => (
            <Route key={r.path} path={r.path} element={r.element} />
          ))}
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </div>
    </div>
  )
}
