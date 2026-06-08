import React from 'react'
import { useRequest } from '../requestContext'
import RiskBadge from '../components/RiskBadge'
import BehaviorAnalytics from '../components/BehaviorAnalytics'
import ZeroTrustStatus from '../components/ZeroTrustStatus'
import LocationAndPatterns from '../components/LocationAndPatterns'

export default function Dashboard() {
  const { username } = useRequest()

  const styles = {
    container: {
      padding: '40px',
      background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
      minHeight: '100vh',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    },
    header: {
      marginBottom: '40px',
    },
    title: {
      fontSize: '32px',
      fontWeight: 'bold',
      color: '#1a202c',
      margin: 0,
    },
    subtitle: {
      fontSize: '16px',
      color: '#718096',
      margin: '8px 0 0 0',
    },
    gridContainer: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
      gap: '20px',
      marginBottom: '40px',
    },
    card: {
      background: 'white',
      borderRadius: '12px',
      padding: '24px',
      boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
      transition: 'transform 0.3s ease, box-shadow 0.3s ease',
      cursor: 'pointer',
    },
    cardHover: {
      transform: 'translateY(-4px)',
      boxShadow: '0 12px 20px rgba(0, 0, 0, 0.15)',
    },
    cardTitle: {
      fontSize: '18px',
      fontWeight: '600',
      color: '#2d3748',
      margin: '0 0 12px 0',
    },
    cardContent: {
      fontSize: '14px',
      color: '#4a5568',
      lineHeight: '1.6',
    },
    statsContainer: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
      gap: '16px',
      marginBottom: '40px',
    },
    statCard: {
      background: 'white',
      padding: '20px',
      borderRadius: '8px',
      boxShadow: '0 2px 4px rgba(0, 0, 0, 0.05)',
      textAlign: 'center' as const,
    },
    statValue: {
      fontSize: '28px',
      fontWeight: 'bold',
      color: '#667eea',
      margin: '0 0 8px 0',
    },
    statLabel: {
      fontSize: '12px',
      color: '#718096',
      textTransform: 'uppercase' as const,
      letterSpacing: '0.5px',
      margin: 0,
    },
    badge: {
      display: 'inline-block',
      padding: '6px 12px',
      background: '#edf2f7',
      borderRadius: '20px',
      fontSize: '12px',
      fontWeight: '600',
      color: '#2d3748',
      marginBottom: '16px',
    },
    accentBox: {
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      color: 'white',
      padding: '24px',
      borderRadius: '12px',
      marginBottom: '40px',
    },
    accentTitle: {
      fontSize: '24px',
      fontWeight: 'bold',
      margin: '0 0 12px 0',
    },
    accentText: {
      fontSize: '14px',
      margin: 0,
      opacity: 0.9,
    },
  }

  const [cardHover, setCardHover] = React.useState<string | null>(null)

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1 style={styles.title}>👋 Welcome, {username}!</h1>
        <p style={styles.subtitle}>Your Zero Trust Security Dashboard</p>
      </div>

      <div style={styles.accentBox}>
        <h2 style={styles.accentTitle}>🔐 Your Security Status</h2>
        <p style={styles.accentText}>
          Your account is being continuously monitored for security threats. All activities are logged and analyzed in real-time.
        </p>
      </div>

      <div style={styles.statsContainer}>
        <div style={styles.statCard}>
          <div style={styles.statValue}>✅</div>
          <p style={styles.statLabel}>Account Status</p>
          <p style={styles.cardContent}>Active</p>
        </div>
        <div style={styles.statCard}>
          <div style={styles.statValue}>🔒</div>
          <p style={styles.statLabel}>Risk Level</p>
          <p style={styles.cardContent}>Low</p>
        </div>
        <div style={styles.statCard}>
          <div style={styles.statValue}>📊</div>
          <p style={styles.statLabel}>Sessions</p>
          <p style={styles.cardContent}>1 Active</p>
        </div>
        <div style={styles.statCard}>
          <div style={styles.statValue}>🛡️</div>
          <p style={styles.statLabel}>Protection</p>
          <p style={styles.cardContent}>Enabled</p>
        </div>
      </div>

      <h3 style={{ color: '#2d3748', marginBottom: '16px', fontSize: '18px' }}>📋 Quick Actions</h3>
      <div style={styles.gridContainer}>
        <div
          style={{
            ...styles.card,
            ...(cardHover === 'sessions' ? styles.cardHover : {}),
          }}
          onMouseEnter={() => setCardHover('sessions')}
          onMouseLeave={() => setCardHover(null)}
        >
          <h3 style={styles.cardTitle}>📱 Active Sessions</h3>
          <p style={styles.cardContent}>
            View and manage all your active sessions across different devices.
          </p>
          <p style={{ marginTop: '12px', color: '#667eea', fontWeight: '600', cursor: 'pointer' }}>
            View Sessions →
          </p>
        </div>

        <div
          style={{
            ...styles.card,
            ...(cardHover === 'alerts' ? styles.cardHover : {}),
          }}
          onMouseEnter={() => setCardHover('alerts')}
          onMouseLeave={() => setCardHover(null)}
        >
          <h3 style={styles.cardTitle}>🚨 Security Alerts</h3>
          <p style={styles.cardContent}>
            Monitor security alerts and suspicious activities in real-time.
          </p>
          <p style={{ marginTop: '12px', color: '#667eea', fontWeight: '600', cursor: 'pointer' }}>
            View Alerts →
          </p>
        </div>

        <div
          style={{
            ...styles.card,
            ...(cardHover === 'activity' ? styles.cardHover : {}),
          }}
          onMouseEnter={() => setCardHover('activity')}
          onMouseLeave={() => setCardHover(null)}
        >
          <h3 style={styles.cardTitle}>📈 Activity Log</h3>
          <p style={styles.cardContent}>
            Review your complete activity history and behavioral patterns.
          </p>
          <p style={{ marginTop: '12px', color: '#667eea', fontWeight: '600', cursor: 'pointer' }}>
            View Activity →
          </p>
        </div>
      </div>

      <div style={{ background: 'white', padding: '24px', borderRadius: '12px', boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)', marginTop: '40px' }}>
        <h3 style={{ ...styles.cardTitle, marginBottom: '20px' }}>🛡️ Zero Trust Security</h3>
        <RiskBadge />
        <div style={{ marginTop: '20px', padding: '16px', background: '#f7fafc', borderRadius: '8px' }}>
          <p style={{ fontSize: '14px', color: '#4a5568', margin: 0, lineHeight: '1.6' }}>
            <strong>How it works:</strong> Your account is continuously verified using zero-trust principles. Every action is monitored, 
            and your risk score is calculated in real-time based on behavioral analysis. Stay secure! 🔐
          </p>
        </div>
      </div>

      <div style={{ marginTop: '40px' }}>
        <ZeroTrustStatus />
        <LocationAndPatterns />
        <BehaviorAnalytics />
      </div>
    </div>
  )
}
