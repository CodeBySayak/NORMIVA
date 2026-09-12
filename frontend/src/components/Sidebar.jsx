import React from 'react';

const Sidebar = ({ user, conversations, activeConversationId, loadConversation, onLogout, onNewChat }) => {
  return (
    <div className="sidebar" style={{
      width: '260px', 
      background: 'rgba(7, 11, 18, 0.85)', 
      borderRight: '1px solid rgba(255, 255, 255, 0.1)',
      display: 'flex',
      flexDirection: 'column',
      height: '100vh',
      backdropFilter: 'blur(20px)',
      position: 'relative',
      zIndex: 10
    }}>
      <div style={{padding: '1.5rem', borderBottom: '1px solid rgba(255, 255, 255, 0.1)'}}>
        <h2 style={{fontSize: '1.2rem', color: '#fff', marginBottom: '1rem'}}>Hello, {user.name}</h2>
        <button className="btn-primary" onClick={onNewChat} style={{width: '100%', fontSize: '0.9rem', padding: '0.5rem'}}>+ New Chat</button>
      </div>

      <div style={{flex: 1, overflowY: 'auto', padding: '1rem 0'}}>
        <div style={{padding: '0 1rem', fontSize: '0.75rem', color: '#8792A3', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '0.5rem'}}>Your History</div>
        {conversations.map(conv => (
          <div 
            key={conv.id} 
            onClick={() => loadConversation(conv.id)}
            style={{
              padding: '0.75rem 1.5rem', 
              cursor: 'pointer',
              background: activeConversationId === conv.id ? 'rgba(255, 153, 51, 0.15)' : 'transparent',
              borderLeft: activeConversationId === conv.id ? '3px solid #FF9933' : '3px solid transparent',
              color: activeConversationId === conv.id ? '#fff' : '#8792A3',
              fontSize: '0.9rem',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis'
            }}
          >
            {conv.title}
          </div>
        ))}
        {conversations.length === 0 && (
          <div style={{padding: '1rem', color: '#8792A3', fontSize: '0.85rem'}}>No past conversations.</div>
        )}
      </div>

      <div style={{padding: '1rem', borderTop: '1px solid rgba(255, 255, 255, 0.1)'}}>
        <button 
          onClick={onLogout}
          style={{
            background: 'transparent',
            border: 'none',
            color: '#ef4444',
            cursor: 'pointer',
            fontSize: '0.9rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            width: '100%'
          }}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>
          Logout
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
