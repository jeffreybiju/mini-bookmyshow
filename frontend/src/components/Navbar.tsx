import React from 'react';
import { useAuth } from '../context/AuthContext';

export const Navbar: React.FC = () => {
  const { user, logout } = useAuth();

  if (!user) return null;

  return (
    <nav
      style={{
        padding: '1rem 2rem',
        backgroundColor: '#1f2533',
        color: '#ffffff',
      }}
    >
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <h2 style={{ margin: 0, color: '#f84464' }}>
          BookMyShow
        </h2>

        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <span>
            Welcome, <strong>{user.name}</strong>
          </span>

          <button
            onClick={logout}
            style={{
              padding: '6px 14px',
              backgroundColor: '#f84464',
              color: '#fff',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer',
              fontWeight: 'bold',
            }}
          >
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
};