import React from 'react'
import { useRequest } from '../../requestContext'
import { Navigate } from 'react-router-dom'

const ZTAccessGuard: React.FC<{ children: React.ReactNode }> = ({ children }: { children: React.ReactNode }) => {
  const { risk } = useRequest()
  // If risk exceeds threshold (0.8), redirect to risk-blocked
  if (risk >= 0.8) {
    return <Navigate to="/risk-blocked" replace />
  }
  return <>{children}</>
}

export default ZTAccessGuard
