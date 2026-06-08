import React from 'react'
import { useRequest } from '../requestContext'

interface LocationAndPatternsProps {
  locationData?: any;
  patternData?: any;
}

export default function LocationAndPatterns({ locationData: propLocationData, patternData: propPatternData }: LocationAndPatternsProps = {}) {
  const { locationData: contextLocationData, patternData: contextPatternData } = useRequest()
  
  const locationData = propLocationData || contextLocationData
  const patternData = propPatternData || contextPatternData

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
      gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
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
    sectionTitle: {
      fontSize: '14px',
      fontWeight: '600',
      color: '#2d3748',
      marginTop: '20px',
      marginBottom: '12px',
      paddingTop: '16px',
      borderTop: '1px solid #e2e8f0',
    },
    suspiciousItem: {
      fontSize: '12px',
      padding: '8px 12px',
      borderRadius: '6px',
      marginBottom: '8px',
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
    },
    suspiciousDetected: {
      background: '#fff5f5',
      borderLeft: '4px solid #f56565',
      color: '#742a2a',
    },
    suspiciousClear: {
      background: '#f0fff4',
      borderLeft: '4px solid #48bb78',
      color: '#22543d',
    },
    riskIndicator: (risk: number) => ({
      fontSize: '12px',
      fontWeight: '600',
      padding: '4px 8px',
      borderRadius: '4px',
      background: risk < 0.3 ? '#c6f6d5' : risk < 0.6 ? '#feebc8' : '#fecdd3',
      color: risk < 0.3 ? '#22543d' : risk < 0.6 ? '#7c2d12' : '#742a2a',
      display: 'inline-block',
    }),
    locationBox: {
      background: '#edf2f7',
      padding: '12px',
      borderRadius: '8px',
      fontSize: '13px',
      color: '#2d3748',
      marginBottom: '8px',
    },
    locationBoxTitle: {
      fontWeight: '600',
      marginBottom: '6px',
    },
    patternList: {
      list: {
        paddingLeft: '0',
        margin: '0',
      },
      item: {
        fontSize: '12px',
        padding: '8px 0',
        borderBottom: '1px solid #e2e8f0',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
      },
    },
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        🌍 Location & Suspicious Patterns
      </div>

      <div style={styles.gridContainer}>
        {locationData && (
          <>
            <div style={styles.card}>
              <div style={styles.cardTitle}>Current Country</div>
              <div style={styles.cardValue}>{locationData.country || 'Unknown'}</div>
              <div style={styles.cardLabel}>{locationData.city || 'Unknown'}</div>
            </div>

            <div style={styles.card}>
              <div style={styles.cardTitle}>IP Address</div>
              <div style={{ ...styles.cardValue, fontSize: '14px', fontFamily: 'monospace' }}>
                {locationData.ip_address?.substring(0, 12)}...
              </div>
              <div style={styles.cardLabel}>{locationData.isp || 'Unknown ISP'}</div>
            </div>

            <div style={styles.card}>
              <div style={styles.cardTitle}>Location Risk</div>
              {patternData?.location_risk !== undefined ? (
                <>
                  <div style={styles.riskIndicator(patternData.location_risk)}>
                    {(patternData.location_risk * 100).toFixed(0)}% Risk
                  </div>
                  <div style={styles.cardLabel}>GeoIP-based assessment</div>
                </>
              ) : (
                <div style={styles.cardLabel}>Calculating...</div>
              )}
            </div>

            <div style={styles.card}>
              <div style={styles.cardTitle}>Pattern Risk</div>
              {patternData?.pattern_risk !== undefined ? (
                <>
                  <div style={styles.riskIndicator(patternData.pattern_risk)}>
                    {(patternData.pattern_risk * 100).toFixed(0)}% Risk
                  </div>
                  <div style={styles.cardLabel}>Behavior-based assessment</div>
                </>
              ) : (
                <div style={styles.cardLabel}>Calculating...</div>
              )}
            </div>
          </>
        )}
      </div>

      <div style={styles.sectionTitle}>📍 Suspicious Location Alerts</div>
      {patternData?.suspicious_locations ? (
        Object.entries(patternData.suspicious_locations).map(([key, value]: [string, any]) => {
          const display = key.replace(/_/g, ' ').toUpperCase()
          return (
            <div
              key={key}
              style={{
                ...styles.suspiciousItem,
                ...(value ? styles.suspiciousDetected : styles.suspiciousClear),
              }}
            >
              <span>{value ? '⚠️' : '✓'}</span>
              <span>{display}</span>
            </div>
          )
        })
      ) : (
        <div style={styles.suspiciousItem}>No location data available</div>
      )}

      <div style={styles.sectionTitle}>🔍 Suspicious Behavior Patterns</div>
      {patternData?.login_patterns ? (
        <>
          <div style={{ marginBottom: '16px' }}>
            <div style={{ fontSize: '12px', fontWeight: '600', color: '#718096', marginBottom: '8px' }}>
              Login & Access Patterns
            </div>
            <ul style={styles.patternList.list}>
              {Object.entries(patternData.login_patterns).map(([key, value]: [string, any]) => (
                <li key={key} style={styles.patternList.item}>
                  <span>{key.replace(/_/g, ' ').toUpperCase()}</span>
                  <span style={{ color: value ? '#f56565' : '#48bb78', fontWeight: '600' }}>
                    {value ? '⚠️ DETECTED' : '✓ CLEAR'}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          {Object.keys(patternData.access_patterns || {}).length > 0 && (
            <div>
              <div style={{ fontSize: '12px', fontWeight: '600', color: '#718096', marginBottom: '8px' }}>
                Access Patterns
              </div>
              <ul style={styles.patternList.list}>
                {Object.entries(patternData.access_patterns).map(([key, value]: [string, any]) => (
                  <li key={key} style={styles.patternList.item}>
                    <span>{key.replace(/_/g, ' ').toUpperCase()}</span>
                    <span style={{ color: value ? '#f56565' : '#48bb78', fontWeight: '600' }}>
                      {value ? '⚠️ DETECTED' : '✓ CLEAR'}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      ) : (
        <div style={{ fontSize: '12px', color: '#4a5568' }}>Analyzing behavioral patterns...</div>
      )}

      {locationData && (
        <div style={styles.sectionTitle}>📍 Location Details</div>
      )}
      {locationData && (
        <div style={styles.locationBox}>
          <div style={styles.locationBoxTitle}>Current Location</div>
          <div style={{ fontSize: '12px', lineHeight: '1.6', color: '#4a5568' }}>
            <div>
              <strong>Country:</strong> {locationData.country}
            </div>
            <div>
              <strong>City:</strong> {locationData.city}, {locationData.state}
            </div>
            <div>
              <strong>Coordinates:</strong> {locationData.latitude?.toFixed(2)}, {locationData.longitude?.toFixed(2)}
            </div>
            <div>
              <strong>ISP:</strong> {locationData.isp}
            </div>
            <div>
              <strong>IP:</strong> {locationData.ip_address}
            </div>
            <div style={{ fontSize: '11px', marginTop: '8px', color: '#718096' }}>
              Last updated: {new Date(locationData.timestamp).toLocaleTimeString()}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
