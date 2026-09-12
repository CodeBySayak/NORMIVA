import React from 'react';
import SpotlightCard from './SpotlightCard';
import { useTranslation } from '../i18n';

const CertificationAssistant = ({ setActiveTab, setChatInput, language }) => {
  const t = useTranslation(language);
  const cards = [
    {title: "Certification Process", icon: "📋", q: "What is the BIS certification process?"},
    {title: "Compulsory Certification", icon: "⚠️", q: "Is BIS certification compulsory?"},
    {title: "BIS Schemes", icon: "🏢", q: "What are the different BIS schemes?"},
    {title: "Application", icon: "📝", q: "How do I apply for a BIS licence?"},
    {title: "Testing & Product Manuals", icon: "🧪", q: "Where can I find product manuals?"}
  ];

  return (
    <div style={{display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden'}} className="fade-in">
      <div style={{padding: '2rem', flex: 1, overflowY: 'auto'}}>
        <div style={{textAlign: 'center', marginBottom: '3rem'}}>
          <h2 style={{margin: '0 0 0.5rem 0', fontSize: '1.8rem', color: 'var(--text-primary)'}}>{t('cert.title')}</h2>
          <p style={{margin: 0, color: 'var(--text-secondary)', fontSize: '1.1rem'}}>{t('cert.subtitle')}</p>
        </div>
        
        <div className="grid-cards">
          {cards.map(card => (
            <SpotlightCard 
              key={card.title}
              className="dark-feature-card quick-action-card"
              onClick={() => {
                setActiveTab('chat');
                setChatInput(card.q);
                setTimeout(() => {
                    const form = document.querySelector('.input-wrapper');
                    if(form) form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
                }, 100);
              }}
            >
              <div className="card-content">
                <div style={{fontSize: '2.5rem'}}>{card.icon}</div>
                <div style={{fontWeight: '600', fontSize: '1.1rem'}}>{card.title}</div>
                <div className="card-hint">{t('cert.ask')}</div>
              </div>
            </SpotlightCard>
          ))}
        </div>
      </div>
    </div>
  );
};

export default CertificationAssistant;
