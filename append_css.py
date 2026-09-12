css_content = """
/* Phase 12: Team Section & Footer */
.team-section {
  padding: 4rem 2rem;
  margin-top: 4rem;
  position: relative;
  z-index: 10;
}

.team-section::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background-image: radial-gradient(rgba(255, 255, 255, 0.05) 1px, transparent 1px);
  background-size: 30px 30px;
  opacity: 0.3;
  z-index: -1;
  pointer-events: none;
}

.team-header {
  margin-bottom: 3rem;
}

.team-header h2 {
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.8rem;
  letter-spacing: 2px;
  color: var(--accent-saffron);
  margin-bottom: 0.5rem;
}

.team-header p {
  color: var(--text-secondary);
  font-size: 1rem;
  max-width: 600px;
  margin: 0 auto;
}

.team-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
  max-width: 1000px;
  margin: 0 auto 4rem auto;
}

@media (max-width: 900px) {
  .team-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .team-grid {
    grid-template-columns: 1fr;
  }
}

.team-card {
  background: rgba(20, 28, 43, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 16px;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  backdrop-filter: blur(12px);
  position: relative;
  overflow: hidden;
}

.team-card::after {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0);
  border-radius: 16px;
  transition: box-shadow 0.3s ease;
  pointer-events: none;
}

.team-card:hover {
  transform: translateY(-5px);
  background: rgba(30, 40, 60, 0.8);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4), 0 0 20px rgba(255, 153, 51, 0.1);
}

.team-card:hover::after {
  box-shadow: inset 0 0 0 1px rgba(255, 153, 51, 0.3);
}

.team-portrait-wrapper {
  width: 140px;
  height: 140px;
  border-radius: 50%;
  margin-bottom: 1.2rem;
  overflow: hidden;
  border: 3px solid rgba(255, 255, 255, 0.1);
  transition: transform 0.3s ease, border-color 0.3s ease;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.3);
}

.team-card:hover .team-portrait-wrapper {
  transform: scale(1.05);
  border-color: rgba(255, 153, 51, 0.5);
}

.team-portrait {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.team-info h3 {
  font-size: 1.15rem;
  color: var(--text-primary);
  margin-bottom: 0.3rem;
  transition: color 0.3s ease;
}

.team-card:hover .team-info h3 {
  color: var(--accent-saffron);
}

.team-info p {
  font-size: 0.85rem;
  color: var(--accent-green);
  font-weight: 500;
  opacity: 0.9;
}

.sih-statement {
  margin: 3rem auto;
  max-width: 800px;
  padding: 2rem;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 12px;
  border-left: 4px solid var(--accent-saffron);
}

.sih-primary {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.5rem;
}

.sih-secondary {
  font-size: 0.95rem;
  color: var(--text-secondary);
  line-height: 1.6;
}

.disclaimer-statement {
  margin: 2rem auto;
  max-width: 800px;
  font-size: 0.8rem;
  color: rgba(255, 255, 255, 0.4);
  line-height: 1.5;
}

/* Footer */
.footer-section {
  background: rgba(5, 8, 15, 0.9);
  padding: 3rem 2rem 1.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  margin-top: auto;
  z-index: 10;
  position: relative;
}

.footer-container {
  max-width: 1200px;
  margin: 0 auto;
}

.footer-top {
  display: flex;
  justify-content: center;
  align-items: center;
  text-align: center;
  margin-bottom: 2rem;
}

.footer-brand {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.footer-logo-wrapper {
  margin-bottom: 1rem;
  filter: drop-shadow(0 0 10px rgba(255, 153, 51, 0.2));
}

.footer-title {
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.2rem;
  color: var(--accent-saffron);
  margin-bottom: 0.5rem;
}

.footer-description {
  color: var(--text-secondary);
  font-size: 0.9rem;
  max-width: 400px;
}

.footer-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
  margin: 2rem 0;
}

.footer-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.85rem;
  color: var(--text-secondary);
}

@media (max-width: 768px) {
  .footer-bottom {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
}

.text-center {
  text-align: center;
}

/* Reduced Motion */
@media (prefers-reduced-motion: reduce) {
  .team-card, .team-card:hover, .team-card::after, .team-card:hover::after,
  .team-portrait-wrapper, .team-card:hover .team-portrait-wrapper,
  .team-portrait, .team-info h3 {
    transition: none !important;
    transform: none !important;
    animation: none !important;
  }
}
"""
with open("frontend/src/index.css", "a") as f:
    f.write(css_content)
