import React from 'react';
import NormivaLogo from './NormivaLogo';

const Footer = () => {
  return (
    <footer className="footer-section fade-in">
      <div className="footer-container">
        <div className="footer-top">
          <div className="footer-brand">
            <div className="footer-logo-wrapper">
              <NormivaLogo />
            </div>
            <h3 className="footer-title">Intelligent Standards & BIS Assistant</h3>
            <p className="footer-description">
              AI-powered assistance for navigating Indian Standards, BIS certification and official guidance.
            </p>
          </div>
        </div>

        <div className="footer-divider"></div>

        <div className="footer-bottom">
          <div className="footer-sih">
            <p>Developed as part of<br/><strong>Smart India Hackathon (SIH) 2026</strong></p>
          </div>
          <div className="footer-copyright">
            <p>&copy; 2026 NORMIVA &mdash; All Rights Reserved.</p>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
