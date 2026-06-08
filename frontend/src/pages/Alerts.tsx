import React, { useEffect, useState } from 'react'
import { fetchAlerts } from '../api/alert.api'

export default function Alerts(){
  const [alerts, setAlerts] = useState<any[]>([])
  useEffect(()=>{
    fetchAlerts().then(r => setAlerts(r.alerts || []))
  },[])

  return (
    <div>
      <h2>Alerts</h2>
      <ul>
        {alerts.map((a: any, i: number) => <li key={i}>{JSON.stringify(a)}</li>)}
      </ul>
    </div>
  )
}
