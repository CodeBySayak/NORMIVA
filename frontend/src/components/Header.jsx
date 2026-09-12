import React, { useState, useEffect } from 'react';
import NormivaLogo from './NormivaLogo';
import { useTranslation } from '../i18n';

const LiveClock = () => {
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  const dateOptions = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
  const timeOptions = { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true };

  return (
    <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', fontFamily: 'var(--font-tech)' }}>
      <div>{time.toLocaleDateString(undefined, dateOptions)}</div>
      <div style={{ color: 'var(--accent-saffron)' }}>{time.toLocaleTimeString(undefined, timeOptions)}</div>
    </div>
  );
};

const Header = ({ activeTab, setActiveTab, backendStatus, language, setLanguage, user, onLoginClick }) => {
  const t = useTranslation(language);
  
  return (
    <header className="header" style={{flexDirection: 'column', alignItems: 'center', paddingBottom: 0, gap: '1.5rem'}}>
      {/* First Row: Date/Time (Left), Logo (Center), Language (Right) */}
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%'}}>
        
        {/* Left: Date & Time */}
        <div style={{ flex: 1, display: 'flex', justifyContent: 'flex-start' }}>
          <LiveClock />
        </div>

        {/* Center: Logo */}
        <div style={{ flex: 1, display: 'flex', justifyContent: 'center' }}>
          <NormivaLogo />
        </div>

        {/* Right: Actions */}
        <div style={{ flex: 1, display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '1rem' }}>
          {!user && (
            <button 
              className="btn-secondary" 
              onClick={onLoginClick}
              style={{ padding: '0.4rem 1rem', fontSize: '0.9rem' }}
            >
              Login / Sign Up
            </button>
          )}
          <select 
            value={language} 
            onChange={(e) => setLanguage(e.target.value)}
            style={{
              background: 'rgba(255, 255, 255, 0.1)',
              color: 'var(--text-primary)',
              border: '1px solid var(--border-color)',
              padding: '0.5rem 1rem',
              borderRadius: '8px',
              outline: 'none',
              cursor: 'pointer',
              fontFamily: 'inherit',
              backdropFilter: 'blur(10px)'
            }}
          >
            <option value="auto">🌐 Auto Detect</option>
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
            <option value="bn">বাংলা</option>
            <option value="ta">தமிழ்</option>
            <option value="te">తెలుగు</option>
            <option value="mr">मराठी</option>
          </select>
        </div>

      </div>

      {/* Second Row: Navigation Tabs */}
      <div style={{
        display: 'flex', 
        justifyContent: 'space-between',
        alignItems: 'center',
        borderBottom: '1px solid var(--border-color)', 
        width: '100%', 
        paddingBottom: '0.5rem'
      }}>
        <div style={{ flex: 1, display: 'flex', justifyContent: 'flex-start' }}>
          <button 
            className={`nav-tab ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
            style={{ fontSize: '1.1rem', padding: '0.5rem 1.5rem' }}
          >
            {t('nav.chat')}
          </button>
        </div>

        <div style={{ flex: 1, display: 'flex', justifyContent: 'center' }}>
          <button 
            className={`nav-tab ${activeTab === 'finder' ? 'active' : ''}`}
            onClick={() => setActiveTab('finder')}
            style={{ fontSize: '1.1rem', padding: '0.5rem 1.5rem' }}
          >
            {t('nav.finder')}
          </button>
        </div>

        <div style={{ flex: 1, display: 'flex', justifyContent: 'flex-end' }}>
          <button 
            className={`nav-tab ${activeTab === 'certification' ? 'active' : ''}`}
            onClick={() => setActiveTab('certification')}
            style={{ fontSize: '1.1rem', padding: '0.5rem 1.5rem' }}
          >
            {t('nav.cert')}
          </button>
        </div>
      </div>
    </header>
  );
};

export default Header;
