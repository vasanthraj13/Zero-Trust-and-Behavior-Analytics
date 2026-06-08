import React from 'react'
import { useRequest } from '../requestContext'

export default function ZeroTrustStatus() {
  const { zeroTrustStatus, deviceContext } = useRequest()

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
    statusBox: {
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      color: 'white',
      padding: '20px',
      borderRadius: '8px',
      marginBottom: '20px',
      textAlign: 'center' as const,
    },
    statusTitle: {
      fontSize: '14px',
      fontWeight: '600',
      opacity: 0.9,
      marginBottom: '8px',
    },
    statusValue: {
      fontSize: '28px',
      fontWeight: 'bold',
      marginBottom: '8px',
    },
    statusDetail: {
      fontSize: '12px',
      opacity: 0.85,
    },
    checkContainer: {
      display: 'grid',
      gridTemplateColumns: '1fr 1fr',
      gap: '12px',
      marginBottom: '20px',
    },
    checkItem: {
      padding: '12px',
      borderRadius: '8px',
      border: '1px solid #e2e8f0',
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
    },
    checkItemPass: {
      background: '#f0fff4',
      borderColor: '#c6f6d5',
    },
    checkItemFail: {
      background: '#fff5f5',
      borderColor: '#fecdd3',
    },
    checkIcon: {
      fontSize: '16px',
    },
    checkText: {
      fontSize: '12px',
      fontWeight: '500',
      color: '#2d3748',
    },
    deviceSection: {
      marginTop: '20px',
      paddingTop: '20px',
      borderTop: '1px solid #e2e8f0',
    },
    deviceTitle: {
      fontSize: '14px',
      fontWeight: '600',
      color: '#2d3748',
      marginBottom: '12px',
    },
    deviceInfo: {
      fontSize: '12px',
      color: '#4a5568',
      padding: '8px 0',
      borderBottom: '1px solid #e2e8f0',
      display: 'flex',
      justifyContent: 'space-between',
    },
    riskLevel: (risk: string) => ({
      fontSize: '12px',
      fontWeight: '600',
      padding: '4px 8px',
      borderRadius: '4px',
      background: risk === 'low' ? '#c6f6d5' : risk === 'medium' ? '#feebc8' : '#fecdd3',
      color: risk === 'low' ? '#22543d' : risk === 'medium' ? '#7c2d12' : '#742a2a',
      display: 'inline-block',
    }),
    requiredChecks: {
      marginTop: '12px',
      padding: '12px',
      background: '#fff5f5',
      borderRadius: '8px',
      border: '1px solid #fecdd3',
    },
    requiredCheckTitle: {
      fontSize: '12px',
      fontWeight: '600',
      color: '#742a2a',
      marginBottom: '8px',
    },
  }

  const checksMap = {
    password_strong: '🔐 Strong Password',
    account_active: '✓ Account Active',
    mfa_eligible: '2️⃣ MFA Available',
    session_risk_low: '📊 Low Risk Session',
    location_verified: '🌍 Location Verified',
    device_verified: '🖥️ Device Verified',
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        🛡️ Zero-Trust Verification Status
      </div>

      {zeroTrustStatus && (
        <>
          <div style={styles.statusBox}>
            <div style={styles.statusTitle}>Overall Status</div>
            <div style={styles.statusValue}>{zeroTrustStatus.verification_status}</div>
            <div style={styles.statusDetail}>
              {zeroTrustStatus.checks_passed}/{zeroTrustStatus.checks_total} security checks passed
            </div>
          </div>

          <div style={styles.checkContainer}>
            {Object.entries(checksMap).map(([key, label]: [string, string]) => {
              const passed = !zeroTrustStatus.required_checks?.[key]
              return (
                <div
                  key={key}
                  style={{
                    ...styles.checkItem,
                    ...(passed ? styles.checkItemPass : styles.checkItemFail),
                  }}
                >
                  <span style={styles.checkIcon}>{passed ? '✓' : '✗'}</span>
                  <span style={styles.checkText}>{label}</span>
                </div>
              )
            })}
          </div>

          {Object.keys(zeroTrustStatus.required_checks || {}).length > 0 && (
            <div style={styles.requiredChecks}>
              <div style={styles.requiredCheckTitle}>⚠️ Required Actions</div>
              {Object.keys(zeroTrustStatus.required_checks).map(check => (
                <div key={check} style={{ fontSize: '12px', color: '#742a2a', marginBottom: '4px' }}>
                  • {checksMap[check as keyof typeof checksMap] || check}
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {deviceContext && (
        <div style={styles.deviceSection}>
          <div style={styles.deviceTitle}>📱 Device Context</div>
          <div style={styles.deviceInfo}>
            <span>Device ID</span>
            <span style={{ fontFamily: 'monospace', fontSize: '11px' }}>
              {deviceContext.device_id?.substring(0, 8)}...
            </span>
          </div>
          <div style={styles.deviceInfo}>
            <span>Trust Status</span>
            <span style={styles.riskLevel(deviceContext.device_trust_status === 'trusted' ? 'low' : 'high')}>
              {deviceContext.device_trust_status?.toUpperCase()}
            </span>
          </div>
          <div style={styles.deviceInfo}>
            <span>Device Risk Level</span>
            <span style={styles.riskLevel(deviceContext.device_risk_level)}>
              {deviceContext.device_risk_level?.toUpperCase()}
            </span>
          </div>
          <div style={styles.deviceInfo}>
            <span>New Device</span>
            <span>{deviceContext.is_new_device ? '🆕 YES - First Login' : '✓ Known Device'}</span>
          </div>
          <div style={styles.deviceInfo}>
            <span>Previous Devices</span>
            <span>{deviceContext.device_count || 1}</span>
          </div>
          {deviceContext.requires_additional_verification && (
            <div style={{ marginTop: '12px', padding: '12px', background: '#feebc8', borderRadius: '8px', fontSize: '12px', color: '#7c2d12' }}>
              ℹ️ This is a new device. Additional verification may be required for sensitive operations.
            </div>
          )}
        </div>
      )}
    </div>
  )
}
