import React from 'react'
import { useRequest } from '../requestContext'

export default function RiskBadge(){
  const { risk } = useRequest()
  return <span className="badge">Risk: {risk.toFixed(2)}</span>
}
