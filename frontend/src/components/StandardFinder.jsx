import React from 'react';
import { useTranslation } from '../i18n';
import SpotlightCard from './SpotlightCard';

const StandardFinder = ({ 
  finderQuery, setFinderQuery, handleFinderSearch, isFinderLoading, 
  finderResults, selectedStandard, setSelectedStandard, language 
}) => {
  const t = useTranslation(language);

  return (
    <div style={{display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden'}} className="fade-in">
      <div className="finder-header">
        <h2 style={{margin: '0 0 1rem 0', fontSize: '1.2rem', color: 'var(--text-primary)'}}>{t('finder.title') || 'Intelligent Standard Finder'}</h2>
        <form style={{display: 'flex', gap: '0.5rem'}} onSubmit={(e) => handleFinderSearch(e)}>
          <input 
            type="text" 
            placeholder={t('finder.placeholder') || "Describe a product, material, or testing requirement..."}
            value={finderQuery}
            onChange={(e) => setFinderQuery(e.target.value)}
            className="finder-input"
          />
          <button type="submit" disabled={isFinderLoading} className="btn-primary finder-submit">
            {isFinderLoading ? (t('finder.searching') || 'Searching...') : (t('finder.search') || 'Search')}
          </button>
        </form>
        <div style={{marginTop: '1rem', display: 'flex', gap: '0.5rem', flexWrap: 'wrap'}}>
          {[
            { key: 'milk', label: t('chip.milk') || 'milk products', q: 'milk products' },
            { key: 'food', label: t('chip.food') || 'food safety testing', q: 'food safety testing' },
            { key: 'oil', label: t('chip.oil') || 'edible oils', q: 'edible oils' },
            { key: 'wheat', label: t('chip.wheat') || 'wheat products', q: 'wheat products' }
          ].map(chip => (
            <button key={chip.key} onClick={() => handleFinderSearch(null, chip.q)} className="finder-chip">
              {chip.label}
            </button>
          ))}
        </div>
      </div>

      <div className="finder-content">
        <div style={{flex: selectedStandard ? '1' : '100%', transition: 'all 0.3s ease', maxWidth: selectedStandard ? '50%' : '100%'}}>
          {finderResults.length > 0 && (
            <div style={{marginBottom: '1rem', color: 'var(--text-secondary)', fontSize: '0.9rem'}}>
              {t('finder.relevant') || 'Potentially relevant standards (Source: BIS Standard Metadata)'}
            </div>
          )}
          <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
            {finderResults.map(res => (
              <SpotlightCard 
                key={res.id} 
                onClick={() => setSelectedStandard(res)}
                className={`dark-feature-card finder-result-card ${selectedStandard?.id === res.id ? 'selected' : ''}`}
                style={{ padding: '1.2rem', marginBottom: '1rem', cursor: 'pointer' }}
              >
                <div className="tech-font" style={{color: 'var(--accent-saffron)', fontWeight: 'bold', marginBottom: '0.25rem'}}>{res.is_number}</div>
                <div style={{fontWeight: '500', marginBottom: '0.5rem', lineHeight: '1.4'}}>{res.title}</div>
                <div style={{display: 'flex', gap: '1rem', fontSize: '0.8rem', color: 'var(--text-secondary)'}}>
                  <span>{res.type_of_standard}</span>
                  <span>•</span>
                  <span>{res.department}</span>
                </div>
              </SpotlightCard>
            ))}
            {finderResults.length === 0 && !isFinderLoading && finderQuery && (
              <div style={{color: 'var(--text-secondary)', textAlign: 'center', marginTop: '2rem'}} className="fade-in">
                {t('finder.no_results') || 'No sufficiently relevant information was found in the current NORMIVA knowledge base.'}
              </div>
            )}
            {isFinderLoading && (
              <div style={{color: 'var(--text-secondary)', textAlign: 'center', marginTop: '2rem'}} className="fade-in pulse-text">
                {t('finder.loading') || 'Finding potentially relevant standards...'}
              </div>
            )}
          </div>
        </div>

        {selectedStandard && (
          <div className="glass-card standard-details-panel fade-in">
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem'}}>
              <h3 className="tech-font" style={{margin: 0, color: 'var(--accent-saffron)', fontSize: '1.4rem'}}>{selectedStandard.is_number}</h3>
              <button onClick={() => setSelectedStandard(null)} className="close-btn">×</button>
            </div>
            
            <h4 style={{margin: '0 0 1.5rem 0', fontSize: '1.1rem', lineHeight: '1.4'}}>{selectedStandard.title}</h4>
            
            <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
              <div>
                <div className="detail-label">Department</div>
                <div>{selectedStandard.department || '--'}</div>
              </div>
              <div>
                <div className="detail-label">Type</div>
                <div>{selectedStandard.type_of_standard || '--'}</div>
              </div>
              <div>
                <div className="detail-label">Classification</div>
                <div>{selectedStandard.group_name} → {selectedStandard.sub_group}</div>
              </div>
              {selectedStandard.certification && selectedStandard.certification !== '--' && (
                <div>
                  <div className="detail-label">Certification</div>
                  <div className="cert-badge">{selectedStandard.certification}</div>
                </div>
              )}
              <div>
                <div className="detail-label">Published</div>
                <div>{selectedStandard.published_on || '--'}</div>
              </div>
              {selectedStandard.degree_of_equivalence && selectedStandard.degree_of_equivalence !== '--' && (
                <div>
                  <div className="detail-label">Degree of Equivalence</div>
                  <div>{selectedStandard.degree_of_equivalence}</div>
                </div>
              )}
              {selectedStandard.superseding_is && selectedStandard.superseding_is !== '--' && (
                <div>
                  <div className="detail-label">Superseding IS</div>
                  <div>{selectedStandard.superseding_is}</div>
                </div>
              )}
            </div>

            <div className="important-notice">
              <strong>Important:</strong> Detailed technical content is not available in the current NORMIVA knowledge base. This record is based on BIS metadata.
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default StandardFinder;
