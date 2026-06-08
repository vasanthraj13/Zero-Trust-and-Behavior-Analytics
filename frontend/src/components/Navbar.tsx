import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useRequest } from '../requestContext'

export default function Navbar(){
  const { user, role, logout } = useRequest()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const styles = {
    navbar: {
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      padding: '16px 24px',
      display: 'flex',
      alignItems: 'center',
      gap: '32px',
      boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    },
    logo: {
      color: 'white',
      textDecoration: 'none',
      fontWeight: 'bold',
      fontSize: '18px',
      display: 'flex',
      alignItems: 'center',
      gap: '8px',
    },
    navLinks: {
      display: 'flex',
      gap: '24px',
    },
    navLink: {
      color: 'white',
      textDecoration: 'none',
      fontSize: '14px',
      fontWeight: '500',
      transition: 'opacity 0.3s ease',
      cursor: 'pointer',
    },
    navLinkHover: {
      opacity: 0.8,
    },
    rightSection: {
      marginLeft: 'auto',
      display: 'flex',
      gap: '16px',
      alignItems: 'center',
    },
    userInfo: {
      color: 'white',
      fontSize: '14px',
      fontWeight: '500',
      padding: '6px 12px',
      background: 'rgba(255, 255, 255, 0.2)',
      borderRadius: '6px',
    },
    logoutBtn: {
      padding: '8px 16px',
      background: 'rgba(255, 255, 255, 0.25)',
      color: 'white',
      border: '2px solid white',
      borderRadius: '6px',
      cursor: 'pointer',
      fontWeight: '600',
      fontSize: '13px',
      transition: 'all 0.3s ease',
    },
    logoutBtnHover: {
      background: 'rgba(255, 255, 255, 0.4)',
    },
  }

  const [hoverBtn, setHoverBtn] = React.useState(false)

  return (
    <div style={styles.navbar}>
      <Link to={role === 'admin' ? '/admin-dashboard' : '/dashboard'} style={styles.logo}>
        🔐 Zero Trust
      </Link>
      
      {user && (
        <div style={styles.navLinks}>
          <Link 
            to="/sessions" 
            style={styles.navLink}
            onMouseEnter={(e) => (e.currentTarget.style.opacity = '0.8')}
            onMouseLeave={(e) => (e.currentTarget.style.opacity = '1')}
          >
            📱 Sessions
          </Link>
          <Link 
            to="/alerts" 
            style={styles.navLink}
            onMouseEnter={(e) => (e.currentTarget.style.opacity = '0.8')}
            onMouseLeave={(e) => (e.currentTarget.style.opacity = '1')}
          >
            🚨 Alerts
          </Link>
          {role === 'admin' && (
            <Link 
              to="/admin-dashboard" 
              style={styles.navLink}
              onMouseEnter={(e) => (e.currentTarget.style.opacity = '0.8')}
              onMouseLeave={(e) => (e.currentTarget.style.opacity = '1')}
            >
              👨‍💼 Admin
            </Link>
          )}
        </div>
      )}

      <div style={styles.rightSection}>
        {user ? (
          <>
            <div style={styles.userInfo}>
              👤 {user} <span style={{ opacity: 0.8 }}>({role})</span>
            </div>
            <button 
              onClick={handleLogout}
              style={{
                ...styles.logoutBtn,
                ...(hoverBtn ? styles.logoutBtnHover : {}),
              }}
              onMouseEnter={() => setHoverBtn(true)}
              onMouseLeave={() => setHoverBtn(false)}
            >
              🚪 Logout
            </button>
          </>
        ) : (
          <Link 
            to="/login" 
            style={{
              ...styles.navLink,
              padding: '8px 16px',
              background: 'rgba(255, 255, 255, 0.2)',
              borderRadius: '6px',
            }}
          >
            Login
          </Link>
        )}
      </div>
    </div>
  )
}
