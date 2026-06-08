import React from 'react'
import { useRequest } from '../requestContext'

export default function BehaviorAnalytics() {
  const { anomalyScore, behaviorMetrics, zeroTrustStatus, deviceContext } = useRequest()

  const getAnomalyColor = (score: number) => {
    if (score < 0.3) return '#48bb78' // green
    if (score < 0.6) return '#ed8936' // orange
    return '#f56565' // red
  }

  const getAnomalyLabel = (score: number) => {
    if (score < 0.3) return 'LOW'
    if (score < 0.6) return 'MEDIUM'
    return 'HIGH'
  }

  const styles = {
    container: {
      background: 'white',
      borderRadius: '12px',
      padding: '24px',
      boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
      marginBottom: '24px',
    },
    header: {
      fontSize: '20px',
      fontWeight: '600',
      color: '#1a202c',
      marginBottom: '20px',
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
    },
    gridContainer: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
      gap: '16px',
      marginBottom: '24px',
    },
    card: {
      background: '#f7fafc',
      padding: '16px',
      borderRadius: '8px',
      border: '1px solid #e2e8f0',
    },
    cardTitle: {
      fontSize: '12px',
      fontWeight: '600',
      color: '#718096',
      textTransform: 'uppercase' as const,
      letterSpacing: '0.5px',
      marginBottom: '8px',
    },
    cardValue: {
      fontSize: '24px',
      fontWeight: 'bold',
      color: '#2d3748',
      marginBottom: '4px',
    },
    cardLabel: {
      fontSize: '12px',
      color: '#4a5568',
    },
    anomalyScore: {
      fontSize: '14px',
      fontWeight: '600',
      padding: '4px 8px',
      borderRadius: '4px',
      background: getAnomalyColor(anomalyScore),
      color: 'white',
      display: 'inline-block',
    },
    riskFactor: {
      fontSize: '13px',
      color: '#4a5568',
      padding: '8px 0',
      borderBottom: '1px solid #e2e8f0',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
    },
    indicator: {
      display: 'inline-block',
      width: '10px',
      height: '10px',
      borderRadius: '50%',
      marginRight: '8px',
    },
    sectionTitle: {
      fontSize: '14px',
      fontWeight: '600',
      color: '#2d3748',
      marginTop: '20px',
      marginBottom: '12px',
      paddingTop: '16px',
      borderTop: '1px solid #e2e8f0',
    },
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        📊 Behavioral Analytics
      </div>

      <div style={styles.gridContainer}>
        <div style={styles.card}>
          <div style={styles.cardTitle}>Anomaly Score</div>
          <div style={styles.cardValue}>
            <span style={styles.anomalyScore}>{getAnomalyLabel(anomalyScore)}</span>
          </div>
          <div style={styles.cardLabel}>{(anomalyScore * 100).toFixed(1)}% deviation</div>
        </div>

        {behaviorMetrics?.behavior && (
          <>
            <div style={styles.card}>
              <div style={styles.cardTitle}>Login Attempts (24h)</div>
              <div style={styles.cardValue}>{behaviorMetrics.behavior.login_attempts_24h || 1}</div>
              <div style={styles.cardLabel}>Within normal range</div>
            </div>

            <div style={styles.card}>
              <div style={styles.cardTitle}>Session Duration</div>
              <div style={styles.cardValue}>—</div>
              <div style={styles.cardLabel}>Just started</div>
            </div>

            <div style={styles.card}>
              <div style={styles.cardTitle}>Login Pattern</div>
              <div style={styles.cardValue}>{behaviorMetrics.behavior.typical_login_time || 'Normal'}</div>
              <div style={styles.cardLabel}>Consistent behavior</div>
            </div>
          </>
        )}
      </div>

      <div style={styles.sectionTitle}>🚨 Risk Factors</div>
      {behaviorMetrics?.risk_factors ? (
        Object.entries(behaviorMetrics.risk_factors).map(([key, value]: [string, any]) => (
          <div key={key} style={styles.riskFactor}>
            <span>
              <span style={{
                ...styles.indicator,
                background: value ? '#f56565' : '#48bb78'
              }}></span>
              {key.replace(/_/g, ' ').toUpperCase()}
            </span>
            <span style={{ color: value ? '#f56565' : '#48bb78', fontWeight: '600' }}>
              {value ? '⚠️ DETECTED' : '✓ CLEAR'}
            </span>
          </div>
        ))
      ) : (
        <div style={styles.riskFactor}>No risk factors detected</div>
      )}

      <div style={styles.sectionTitle}>🔍 Behavioral Indicators</div>
      {behaviorMetrics?.behavioral_indicators ? (
        Object.entries(behaviorMetrics.behavioral_indicators).map(([key, value]: [string, any]) => (
          <div key={key} style={styles.riskFactor}>
            <span>{key.replace(/_/g, ' ').toUpperCase()}</span>
            <span style={{ fontWeight: '600' }}>{value}</span>
          </div>
        ))
      ) : (
        <div style={styles.riskFactor}>Analyzing baseline behavior...</div>
      )}
    </div>
  )
}
