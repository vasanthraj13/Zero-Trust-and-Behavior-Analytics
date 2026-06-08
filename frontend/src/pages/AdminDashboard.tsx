import React, { useEffect, useState } from 'react'
import { useRequest } from '../requestContext'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import LocationAndPatterns from '../components/LocationAndPatterns'

export default function AdminDashboard() {
  const { token, role } = useRequest()
  const navigate = useNavigate()
  const [dashboard, setDashboard] = useState<any>(null)
  const [threats, setThreats] = useState<any[]>([])
  const [riskAnalytics, setRiskAnalytics] = useState<any>(null)
  const [selectedUser, setSelectedUser] = useState<any>(null)
  const [users, setUsers] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [tabIndex, setTabIndex] = useState(0)
  const [confirmDialog, setConfirmDialog] = useState<any>(null)
  const [actionLoading, setActionLoading] = useState(false)

  useEffect(() => {
    if (role !== 'admin') {
      navigate('/login')
      return
    }

    const fetchData = async () => {
      try {
        const [dashRes, threatsRes, riskRes, usersRes] = await Promise.all([
          axios.get('http://localhost:8000/api/admin/dashboard', { params: { token } }),
          axios.get('http://localhost:8000/api/admin/threats/realtime', { params: { token } }),
          axios.get('http://localhost:8000/api/admin/analytics/risk', { params: { token } }),
          axios.get('http://localhost:8000/api/admin/users', { params: { token } })
        ])
        setDashboard(dashRes.data)
        setThreats(threatsRes.data.threats || [])
        setRiskAnalytics(riskRes.data)
        setUsers(usersRes.data.users || [])
      } catch (err) {
        console.error('Failed to fetch admin data:', err)
      } finally {
        setLoading(false)
      }
    }

    if (token) fetchData()
    const interval = setInterval(fetchData, 5000)
    return () => clearInterval(interval)
  }, [token, role, navigate])

  const handleTerminateSession = async (sessionId: string) => {
    setActionLoading(true)
    try {
      await axios.post(`http://localhost:8000/api/admin/sessions/${sessionId}/terminate`, {}, {
        params: { token }
      })
      setConfirmDialog(null)
      const res = await axios.get('http://localhost:8000/api/admin/dashboard', { params: { token } })
      setDashboard(res.data)
    } catch (err: any) {
      alert('Error: ' + (err.response?.data?.detail || err.message))
    } finally {
      setActionLoading(false)
    }
  }

  const handleTerminateUser = async (userId: number) => {
    setActionLoading(true)
    try {
      await axios.post(`http://localhost:8000/api/admin/users/${userId}/terminate`, {
        reason: "Security threat detected"
      }, {
        params: { token }
      })
      setConfirmDialog(null)
      const res = await axios.get('http://localhost:8000/api/admin/dashboard', { params: { token } })
      setDashboard(res.data)
    } catch (err: any) {
      alert('Error: ' + (err.response?.data?.detail || err.message))
    } finally {
      setActionLoading(false)
    }
  }

  const handleViewUserDetails = async (userId: number) => {
    try {
      const res = await axios.get(`http://localhost:8000/api/admin/users/${userId}/details`, {
        params: { token }
      })
      setSelectedUser(res.data)
      setTabIndex(4)
    } catch (err: any) {
      alert('Error: ' + (err.response?.data?.detail || err.message))
    }
  }

  if (loading) return <div style={{ padding: '20px' }}>Loading admin dashboard...</div>
  if (!dashboard) return <div style={{ padding: '20px' }}>Failed to load dashboard</div>

  const renderTabs = () => {
    return (
      <div style={{ marginBottom: '20px', borderBottom: '2px solid #e2e8f0' }}>
        <div style={{ display: 'flex', gap: '10px' }}>
          {['Overview', 'Real-Time Threats', 'Risk Analytics', 'User Management', 'User Details'].map((tab, idx) => (
            <button
              key={idx}
              onClick={() => setTabIndex(idx)}
              style={{
                padding: '12px 20px',
                border: 'none',
                background: tabIndex === idx ? '#3b82f6' : '#f3f4f6',
                color: tabIndex === idx ? 'white' : 'black',
                borderRadius: '4px 4px 0 0',
                cursor: 'pointer',
                fontWeight: tabIndex === idx ? 'bold' : 'normal'
              }}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div style={{ padding: '20px' }}>
      <h1>🔐 Admin Security Dashboard</h1>
      {renderTabs()}

      {/* Overview Tab */}
      {tabIndex === 0 && (
        <div>
          <h2>Dashboard Overview</h2>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '30px' }}>
            <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#f5f5f5' }}>
              <h3>Total Users</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold' }}>{dashboard.total_users}</p>
            </div>
            <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#f5f5f5' }}>
              <h3>Active Sessions</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold' }}>{dashboard.active_sessions}</p>
            </div>
            <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#ffe6e6' }}>
              <h3>Blacklisted Users</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: 'red' }}>{dashboard.blacklisted_users}</p>
            </div>
            <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#fff3cd' }}>
              <h3>Alerts (24h)</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold' }}>{dashboard.critical_alerts_24h + dashboard.high_alerts_24h}</p>
            </div>
          </div>

          <h3>💥 Critical Security Metrics</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '30px' }}>
            <div style={{ border: '2px solid #f56565', padding: '15px', borderRadius: '8px', background: '#fff5f5' }}>
              <h4 style={{ margin: 0, color: '#f56565' }}>🆕 Unique Locations (24h)</h4>
              <p style={{ fontSize: '20px', fontWeight: 'bold', margin: '10px 0 0 0' }}>{dashboard.unique_locations_24h || 0}</p>
            </div>
            <div style={{ border: '2px solid #f56565', padding: '15px', borderRadius: '8px', background: '#fff5f5' }}>
              <h4 style={{ margin: 0, color: '#f56565' }}>⚠️ Suspicious Locations</h4>
              <p style={{ fontSize: '20px', fontWeight: 'bold', margin: '10px 0 0 0' }}>{dashboard.suspicious_locations_24h || 0}</p>
            </div>
            <div style={{ border: '2px solid #ed8936', padding: '15px', borderRadius: '8px', background: '#fffaf0' }}>
              <h4 style={{ margin: 0, color: '#ed8936' }}>🔍 Pattern Anomalies</h4>
              <p style={{ fontSize: '20px', fontWeight: 'bold', margin: '10px 0 0 0' }}>{dashboard.suspicious_patterns_24h || 0}</p>
            </div>
            <div style={{ border: '2px solid #9f7aea', padding: '15px', borderRadius: '8px', background: '#faf5ff' }}>
              <h4 style={{ margin: 0, color: '#9f7aea' }}>✈️ Impossible Travel</h4>
              <p style={{ fontSize: '20px', fontWeight: 'bold', margin: '10px 0 0 0' }}>{dashboard.impossible_travel_24h || 0}</p>
            </div>
          </div>

          <h3>📍 Suspicious Locations (24h)</h3>
          {dashboard.suspicious_locations_details?.length > 0 ? (
            <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '30px' }}>
              <thead>
                <tr style={{ background: '#f56565', color: 'white' }}>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Location</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Alert Type</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Risk</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Time</th>
                </tr>
              </thead>
              <tbody>
                {dashboard.suspicious_locations_details.slice(0, 5).map((loc: any, idx: number) => (
                  <tr key={idx} style={{ borderBottom: '1px solid #ddd' }}>
                    <td style={{ padding: '10px', border: '1px solid #ddd' }}>{loc.country}, {loc.city}</td>
                    <td style={{ padding: '10px', border: '1px solid #ddd' }}>{loc.alert_type}</td>
                    <td style={{ padding: '10px', border: '1px solid #ddd', color: loc.risk_level === 'critical' ? '#f56565' : '#ed8936' }}>
                      <strong>{loc.risk_level}</strong>
                    </td>
                    <td style={{ padding: '10px', border: '1px solid #ddd', fontSize: '12px' }}>
                      {new Date(loc.timestamp).toLocaleTimeString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>No suspicious locations detected</p>
          )}
        </div>
      )}

      {/* Real-Time Threats Tab */}
      {tabIndex === 1 && (
        <div>
          <h2>🚨 Real-Time Threat Monitoring</h2>
          <p style={{ color: '#666' }}>Auto-refreshes every 5 seconds</p>
          
          {threats.length > 0 ? (
            <div>
              {threats.slice(0, 20).map((threat: any, idx: number) => (
                <div key={idx} style={{
                  border: threat.severity === 'critical' ? '2px solid #f56565' : threat.severity === 'high' ? '2px solid #ed8936' : '1px solid #cbd5e0',
                  padding: '15px',
                  marginBottom: '10px',
                  borderRadius: '8px',
                  background: threat.severity === 'critical' ? '#fff5f5' : threat.severity === 'high' ? '#fffaf0' : '#fafafa'
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontWeight: 'bold', fontSize: '14px' }}>
                        {threat.severity === 'critical' ? '🔴' : threat.severity === 'high' ? '🟠' : '🟡'} {threat.title}
                      </div>
                      <div style={{ fontSize: '12px', color: '#666', marginTop: '5px' }}>{threat.message}</div>
                      <div style={{ fontSize: '11px', color: '#999', marginTop: '3px' }}>
                        {new Date(threat.timestamp).toLocaleTimeString()}
                      </div>
                    </div>
                    <div style={{
                      padding: '4px 12px',
                      background: threat.severity === 'critical' ? '#f56565' : threat.severity === 'high' ? '#ed8936' : '#ecc94b',
                      color: 'white',
                      borderRadius: '4px',
                      fontSize: '12px',
                      fontWeight: 'bold'
                    }}>
                      {threat.severity.toUpperCase()}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p style={{ padding: '20px', background: '#f0fdf4', borderRadius: '8px', color: '#166534' }}>
              ✓ No active threats detected
            </p>
          )}
        </div>
      )}

      {/* Risk Analytics Tab */}
      {tabIndex === 2 && riskAnalytics && (
        <div>
          <h2>📊 Risk Analytics & Metrics</h2>
          
          <div style={{ marginBottom: '30px' }}>
            <h3>Risk Distribution</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '15px' }}>
              <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#ffe6e6', textAlign: 'center' }}>
                <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>CRITICAL</div>
                <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#f56565' }}>
                  {riskAnalytics.risk_distribution?.critical || 0}
                </div>
              </div>
              <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#ffe6e6', textAlign: 'center' }}>
                <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>HIGH</div>
                <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#ed8936' }}>
                  {riskAnalytics.risk_distribution?.high || 0}
                </div>
              </div>
              <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#fff3cd', textAlign: 'center' }}>
                <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>MEDIUM</div>
                <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#ecc94b' }}>
                  {riskAnalytics.risk_distribution?.medium || 0}
                </div>
              </div>
              <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#e6f9ff', textAlign: 'center' }}>
                <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>LOW</div>
                <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#0891b2' }}>
                  {riskAnalytics.risk_distribution?.low || 0}
                </div>
              </div>
            </div>
          </div>

          <div style={{ marginBottom: '30px' }}>
            <h3>🎯 Top Risk Users</h3>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ background: '#0f172a', color: 'white' }}>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Username</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Max Risk</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Avg Risk</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Sessions</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Level</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Action</th>
                </tr>
              </thead>
              <tbody>
                {riskAnalytics.top_risk_users?.slice(0, 10).map((user: any, idx: number) => (
                  <tr key={idx} style={{ borderBottom: '1px solid #ddd' }}>
                    <td style={{ padding: '10px', border: '1px solid #ddd' }}>{user.username}</td>
                    <td style={{ padding: '10px', border: '1px solid #ddd', color: user.max_risk >= 0.8 ? '#f56565' : '#ed8936' }}>
                      {user.max_risk.toFixed(3)}
                    </td>
                    <td style={{ padding: '10px', border: '1px solid #ddd' }}>{user.avg_risk.toFixed(3)}</td>
                    <td style={{ padding: '10px', border: '1px solid #ddd' }}>{user.session_count}</td>
                    <td style={{ padding: '10px', border: '1px solid #ddd', fontWeight: 'bold', color: user.risk_level === 'critical' ? '#f56565' : user.risk_level === 'high' ? '#ed8936' : '#ecc94b' }}>
                      {user.risk_level.toUpperCase()}
                    </td>
                    <td style={{ padding: '10px', border: '1px solid #ddd' }}>
                      <button
                        onClick={() => handleViewUserDetails(user.user_id)}
                        style={{
                          padding: '5px 10px',
                          background: '#3b82f6',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer',
                          fontSize: '12px'
                        }}
                      >
                        View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div>
            <h3>📈 Alert Trends</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '15px' }}>
              <div style={{ border: '1px solid #cbd5e0', padding: '15px', borderRadius: '8px', background: '#f9fafb' }}>
                <div style={{ fontSize: '14px', fontWeight: 'bold', marginBottom: '10px' }}>Alerts (24h)</div>
                <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#f56565' }}>
                  {riskAnalytics.alerts_trend?.alerts_24h || 0}
                </div>
              </div>
              <div style={{ border: '1px solid #cbd5e0', padding: '15px', borderRadius: '8px', background: '#f9fafb' }}>
                <div style={{ fontSize: '14px', fontWeight: 'bold', marginBottom: '10px' }}>Trend</div>
                <div style={{ fontSize: '16px', color: riskAnalytics.alerts_trend?.trend === 'increasing' ? '#f56565' : '#48bb78' }}>
                  {riskAnalytics.alerts_trend?.trend === 'increasing' ? '📈 Increasing' : '📉 Stable'}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* User Management Tab */}
      {tabIndex === 3 && (
        <div>
          <h2>👥 User Management & Control</h2>
          
          <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '30px' }}>
            <thead>
              <tr style={{ background: '#0f172a', color: 'white' }}>
                <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Username</th>
                <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Role</th>
                <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Sessions</th>
                <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Max Risk</th>
                <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Status</th>
                <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u: any) => (
                <tr key={u.id} style={{ borderBottom: '1px solid #ddd', background: u.is_blacklisted ? '#fff5f5' : 'white' }}>
                  <td style={{ padding: '10px', border: '1px solid #ddd', fontWeight: '600' }}>{u.username}</td>
                  <td style={{ padding: '10px', border: '1px solid #ddd' }}>{u.role}</td>
                  <td style={{ padding: '10px', border: '1px solid #ddd' }}>{u.active_sessions}</td>
                  <td style={{ padding: '10px', border: '1px solid #ddd', color: u.max_risk_score > 0.7 ? 'red' : 'green' }}>
                    {u.max_risk_score.toFixed(2)}
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #ddd', color: u.is_blacklisted ? 'red' : 'green' }}>
                    {u.is_blacklisted ? '🔒 Blacklisted' : '✓ Active'}
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #ddd' }}>
                    <div style={{ display: 'flex', gap: '5px' }}>
                      <button
                        onClick={() => handleViewUserDetails(u.id)}
                        style={{
                          padding: '5px 10px',
                          background: '#3b82f6',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer',
                          fontSize: '12px'
                        }}
                      >
                        Details
                      </button>
                      {u.active_sessions > 0 && (
                        <button
                          onClick={() => setConfirmDialog({ type: 'terminate_user', userId: u.id, username: u.username })}
                          style={{
                            padding: '5px 10px',
                            background: '#f56565',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            cursor: 'pointer',
                            fontSize: '12px'
                          }}
                        >
                          Terminate
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* User Details Tab */}
      {tabIndex === 4 && selectedUser && (
        <div>
          <h2>👤 User Threat Profile: {selectedUser.username}</h2>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '15px', marginBottom: '30px' }}>
            <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#f5f5f5' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Email</div>
              <div style={{ fontSize: '14px', fontWeight: '600' }}>{selectedUser.email}</div>
            </div>
            <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: '#f5f5f5' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Role</div>
              <div style={{ fontSize: '14px', fontWeight: '600' }}>{selectedUser.role}</div>
            </div>
            <div style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '8px', background: selectedUser.is_blacklisted ? '#fff5f5' : '#f0fdf4' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Status</div>
              <div style={{ fontSize: '14px', fontWeight: '600', color: selectedUser.is_blacklisted ? 'red' : 'green' }}>
                {selectedUser.is_blacklisted ? '🔒 Blacklisted' : '✓ Active'}
              </div>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '15px', marginBottom: '30px' }}>
            <div style={{ border: '2px solid #f56565', padding: '15px', borderRadius: '8px', background: '#fff5f5' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Max Risk Score</div>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#f56565' }}>
                {selectedUser.risk_profile.max_risk.toFixed(3)}
              </div>
              <div style={{ fontSize: '11px', color: '#999', marginTop: '5px' }}>{selectedUser.risk_profile.risk_level.toUpperCase()}</div>
            </div>
            <div style={{ border: '1px solid #cbd5e0', padding: '15px', borderRadius: '8px', background: '#f9fafb' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Avg Risk Score</div>
              <div style={{ fontSize: '24px', fontWeight: 'bold' }}>{selectedUser.risk_profile.avg_risk.toFixed(3)}</div>
            </div>
            <div style={{ border: '1px solid #cbd5e0', padding: '15px', borderRadius: '8px', background: '#f9fafb' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Total Sessions</div>
              <div style={{ fontSize: '24px', fontWeight: 'bold' }}>{selectedUser.session_info.total_sessions}</div>
            </div>
            <div style={{ border: '1px solid #cbd5e0', padding: '15px', borderRadius: '8px', background: '#f9fafb' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Active Sessions</div>
              <div style={{ fontSize: '24px', fontWeight: 'bold' }}>{selectedUser.session_info.active_sessions}</div>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '15px', marginBottom: '30px' }}>
            <div style={{ border: '1px solid #cbd5e0', padding: '15px', borderRadius: '8px', background: '#f9fafb' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Unique Locations</div>
              <div style={{ fontSize: '24px', fontWeight: 'bold' }}>{selectedUser.location_info?.unique_locations || 0}</div>
            </div>
            <div style={{ border: '1px solid #cbd5e0', padding: '15px', borderRadius: '8px', background: '#f9fafb' }}>
              <div style={{ fontSize: '12px', color: '#666', marginBottom: '5px' }}>Suspicious Patterns</div>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: selectedUser.pattern_analysis?.suspicious_patterns_detected > 0 ? '#f56565' : '#48bb78' }}>
                {selectedUser.pattern_analysis?.suspicious_patterns_detected || 0}
              </div>
            </div>
          </div>

          {/* Location and Patterns Component */}
          {selectedUser.location_info?.location_history?.length > 0 && (
            <LocationAndPatterns
              locationData={selectedUser.location_info.location_history[0] ? {
                country: selectedUser.location_info.location_history[0].country,
                city: selectedUser.location_info.location_history[0].city,
                ip_address: selectedUser.location_info.location_history[0].ip_address,
                isp: 'Unknown ISP'
              } : undefined}
              patternData={{
                location_risk: selectedUser.risk_profile?.max_risk || 0,
                patterns: selectedUser.pattern_analysis?.recent_suspicious_patterns?.map(p => ({
                  type: p.pattern_type,
                  description: p.description,
                  suspicious: true,
                  confidence: p.confidence
                })) || []
              }}
            />
          )}

          <h3>🌍 Location History</h3>
          {selectedUser.location_info?.location_history?.length > 0 ? (
            <div style={{ marginBottom: '30px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '12px' }}>
                {selectedUser.location_info.location_history.map((loc: any, idx: number) => (
                  <div key={idx} style={{
                    border: '1px solid #e2e8f0',
                    padding: '12px',
                    borderRadius: '8px',
                    background: '#fafafa',
                    fontSize: '13px'
                  }}>
                    <div style={{ fontWeight: '600', marginBottom: '6px' }}>
                      {loc.country}, {loc.city}
                    </div>
                    <div style={{ color: '#666', marginBottom: '4px' }}>
                      IP: {loc.ip_address?.substring(0, 15)}...
                    </div>
                    <div style={{ color: '#666', marginBottom: '4px' }}>
                      Action: {loc.action.replace(/_/g, ' ')}
                    </div>
                    <div style={{ fontSize: '11px', color: '#999' }}>
                      Risk: {(loc.risk_score * 100).toFixed(1)}% | {new Date(loc.timestamp).toLocaleTimeString()}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <p style={{ marginBottom: '30px' }}>No location history available</p>
          )}

          <h3>🔍 Suspicious Pattern Analysis</h3>
          {selectedUser.pattern_analysis?.recent_suspicious_patterns?.length > 0 ? (
            <div style={{ marginBottom: '30px' }}>
              {selectedUser.pattern_analysis.recent_suspicious_patterns.map((pattern: any, idx: number) => (
                <div key={idx} style={{
                  border: '2px solid #f56565',
                  padding: '12px',
                  borderRadius: '8px',
                  background: '#fff5f5',
                  marginBottom: '10px'
                }}>
                  <div style={{ fontWeight: '600', color: '#742a2a', marginBottom: '6px' }}>
                    ⚠️ {pattern.pattern_type}
                  </div>
                  <div style={{ color: '#742a2a', marginBottom: '4px' }}>
                    {pattern.description}
                  </div>
                  <div style={{ fontSize: '12px', color: '#999' }}>
                    Confidence: {(pattern.confidence * 100).toFixed(1)}% | {new Date(pattern.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p style={{ marginBottom: '30px' }}>No suspicious patterns detected</p>
          )}
          {selectedUser.recent_activities?.length > 0 ? (
            <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '30px' }}>
              <thead>
                <tr style={{ background: '#0f172a', color: 'white' }}>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Action</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Status</th>
                  <th style={{ padding: '10px', textAlign: 'left', border: '1px solid #ddd' }}>Time</th>
                </tr>
              </thead>
              <tbody>
                {selectedUser.recent_activities.slice(0, 10).map((act: any, idx: number) => (
                  <tr key={idx} style={{ borderBottom: '1px solid #ddd' }}>
                    <td style={{ padding: '10px', border: '1px solid #ddd' }}>{act.action.replace(/_/g, ' ')}</td>
                    <td style={{ padding: '10px', border: '1px solid #ddd', color: act.status === 'blocked' ? 'red' : act.status === 'suspicious' ? 'orange' : 'green' }}>
                      {act.status}
                    </td>
                    <td style={{ padding: '10px', border: '1px solid #ddd', fontSize: '12px' }}>
                      {new Date(act.timestamp).toLocaleTimeString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>No recent activities</p>
          )}

          <h3>🚨 Recent Alerts</h3>
          {selectedUser.alerts?.length > 0 ? (
            <div>
              {selectedUser.alerts.slice(0, 5).map((alert: any, idx: number) => (
                <div key={idx} style={{ border: '1px solid #cbd5e0', padding: '10px', marginBottom: '10px', borderRadius: '4px', background: '#fafafa' }}>
                  <div style={{ fontWeight: 'bold' }}>{alert.alert_type}</div>
                  <div style={{ fontSize: '12px', color: '#666' }}>{alert.message}</div>
                  <div style={{ fontSize: '11px', color: '#999', marginTop: '5px' }}>
                    Severity: <strong>{alert.severity}</strong> | {new Date(alert.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p>No recent alerts</p>
          )}

          <div style={{ marginTop: '30px', paddingTop: '20px', borderTop: '1px solid #cbd5e0' }}>
            <button
              onClick={() => setConfirmDialog({ type: 'terminate_user', userId: selectedUser.user_id, username: selectedUser.username })}
              style={{
                padding: '10px 20px',
                background: '#f56565',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '14px',
                fontWeight: 'bold'
              }}
            >
              🔒 Terminate User & All Sessions
            </button>
          </div>
        </div>
      )}

      {/* Confirmation Dialog */}
      {confirmDialog && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: 'white',
            padding: '30px',
            borderRadius: '8px',
            maxWidth: '400px',
            boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
          }}>
            <h3 style={{ marginTop: 0 }}>
              {confirmDialog.type === 'terminate_user' ? '⚠️ Terminate User?' : '⚠️ Confirm Action?'}
            </h3>
            <p>
              {confirmDialog.type === 'terminate_user'
                ? `Are you sure you want to terminate all sessions for user "${confirmDialog.username}"? This action cannot be undone.`
                : 'Are you sure you want to proceed?'}
            </p>
            <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
              <button
                onClick={() => setConfirmDialog(null)}
                style={{
                  padding: '10px 20px',
                  background: '#e5e7eb',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer'
                }}
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  if (confirmDialog.type === 'terminate_user') {
                    handleTerminateUser(confirmDialog.userId)
                  }
                }}
                disabled={actionLoading}
                style={{
                  padding: '10px 20px',
                  background: '#f56565',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: actionLoading ? 'not-allowed' : 'pointer',
                  opacity: actionLoading ? 0.6 : 1
                }}
              >
                {actionLoading ? 'Processing...' : 'Confirm'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
