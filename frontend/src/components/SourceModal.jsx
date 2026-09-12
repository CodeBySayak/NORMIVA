import React, { useState, useEffect } from 'react';

const SourceModal = ({ source, onClose, onOpenStandardFinder }) => {
  const [details, setDetails] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!source) return;

    if (source.source_type === 'BIS_STANDARD') {
      const fetchStandardDetails = async () => {
        setIsLoading(true);
        setError(null);
        try {
          const token = localStorage.getItem('normiva_token');
          const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
          const res = await fetch(`http://localhost:8000/api/standards/by-is-number/${encodeURIComponent(source.is_number)}`, { headers, credentials: 'include' });
          if (res.ok) {
            const data = await res.json();
            setDetails(data.data);
          } else {
            setError("Source details are currently unavailable.");
          }
        } catch (err) {
          setError("Source details are currently unavailable.");
        } finally {
          setIsLoading(false);
        }
      };
      fetchStandardDetails();
    } else {
      setDetails(source);
    }
  }, [source]);

  if (!source) return null;

  return (
    <div className="source-modal-overlay" onClick={onClose}>
      <div className="source-modal-drawer" onClick={(e) => e.stopPropagation()}>
        <div className="source-modal-header">
          <h3>SOURCE DETAILS</h3>
          <button className="close-btn" onClick={onClose}>✕</button>
        </div>
        
        <div className="source-modal-content">
          {source.verification_status === 'VERIFIED' ? (
            <div className="source-type-label" style={{background: '#22c55e', color: 'black', fontWeight: 'bold'}}>✓ VERIFIED BIS STANDARD</div>
          ) : source.verification_status === 'PARTIALLY_VERIFIED' ? (
            <div className="source-type-label" style={{background: '#eab308', color: 'black', fontWeight: 'bold'}}>PARTIALLY VERIFIED</div>
          ) : source.verification_status === 'UNVERIFIED' ? (
            <div className="source-type-label" style={{background: '#ef4444', color: 'white', fontWeight: 'bold'}}>UNVERIFIED LOCAL RECORD</div>
          ) : (
            <div className="source-type-label">{source.label || source.source_type.replace('_', ' ')}</div>
          )}
          
          {isLoading ? (
            <div className="loading-state fade-in" style={{textAlign: 'center', marginTop: '2rem'}}>
              <div className="dot-pulse" style={{marginBottom: '1rem'}}><span>.</span><span>.</span><span>.</span></div>
              <p>Loading source details...</p>
            </div>
          ) : error ? (
            <div className="error-state" style={{color: '#ef4444', marginTop: '2rem', textAlign: 'center'}}>
              <p>{error}</p>
            </div>
          ) : details ? (
            <>
              {source.source_type === 'BIS_STANDARD' && (
                <div className="standard-details fade-in">
                  <h2 className="tech-font" style={{color: 'var(--accent-saffron)', margin: '0.5rem 0'}}>{details.is_number}</h2>
                  <h4 style={{marginBottom: '1.5rem'}}>{details.title}</h4>
                  
                  <hr className="divider" />
                  
                  <div className="detail-grid">
                    <div className="detail-row"><span className="label">Department</span><span className="value">{details.department || '--'}</span></div>
                    <div className="detail-row"><span className="label">Type</span><span className="value">{details.type_of_standard || '--'}</span></div>
                    <div className="detail-row"><span className="label">Year</span><span className="value">{details.published_on ? details.published_on.split('-')[0] : '--'}</span></div>
                    <div className="detail-row"><span className="label">Classification</span><span className="value">{details.group_name} → {details.sub_group}</span></div>
                    {details.certification && details.certification !== '--' && (
                      <div className="detail-row"><span className="label">Certification</span><span className="cert-badge">{details.certification}</span></div>
                    )}
                  </div>
                  
                  <hr className="divider" />
                  
                  <div className="important-notice" style={{marginTop: '1.5rem'}}>
                    <strong>Important:</strong> Detailed technical content is not available in the current NORMIVA knowledge base. This record is based on BIS metadata.
                  </div>
                  
                  <div className="source-actions" style={{marginTop: '2rem'}}>
                    {source.verification_status === 'VERIFIED' && source.verification_source && (
                      <a href={source.verification_source.url} target="_blank" rel="noopener noreferrer" className="btn-primary" style={{display: 'block', textAlign: 'center', textDecoration: 'none', marginBottom: '1rem', background: '#22c55e', color: 'black'}}>
                        Open Official BIS Source ↗
                      </a>
                    )}
                    <button 
                      className="btn-primary" 
                      onClick={() => { onClose(); onOpenStandardFinder(details); }}
                      style={{width: '100%'}}
                    >
                      View in Standard Finder
                    </button>
                  </div>
                </div>
              )}

              {source.source_type === 'CERTIFICATION' && (
                <div className="cert-details fade-in">
                  <h4 style={{margin: '1rem 0'}}>{details.question}</h4>
                  <div className="answer-box" style={{background: 'rgba(255,255,255,0.05)', padding: '1rem', borderRadius: '8px', lineHeight: '1.5'}}>
                    <p style={{margin: 0}}>{details.answer}</p>
                  </div>
                  {details.category && (
                    <div className="category-tag" style={{marginTop: '1rem', fontSize: '0.85rem', color: 'var(--text-secondary)'}}>Category: {details.category}</div>
                  )}
                </div>
              )}

              {source.source_type === 'RAG_DOCUMENT' && (
                <div className="rag-details fade-in">
                  <h4 className="tech-font" style={{color: 'var(--accent-saffron)', margin: '1rem 0'}}>{details.is_number}</h4>
                  <div className="doc-meta" style={{marginBottom: '1rem', fontSize: '0.9rem'}}>
                    {details.document_name && <div style={{marginBottom: '0.5rem'}}><strong>Document:</strong> {details.document_name}</div>}
                    <div><strong>Page:</strong> {details.page_number}</div>
                    <div><strong>Clause:</strong> {details.section_clause}</div>
                  </div>
                  <div className="passage-box" style={{background: 'rgba(255,255,255,0.05)', padding: '1rem', borderRadius: '8px', lineHeight: '1.5'}}>
                    <strong style={{display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)'}}>Relevant Passage:</strong>
                    <p style={{margin: 0, whiteSpace: 'pre-wrap'}}>{details.text}</p>
                  </div>
                </div>
              )}

              {source.source_type === 'WEB' && (
                <div className="web-details fade-in">
                  <h4 style={{margin: '1rem 0'}}>{details.title}</h4>
                  <div className="domain-tag" style={{color: '#4a90e2', marginBottom: '1rem'}}>{details.domain}</div>
                  <div className="snippet-box" style={{background: 'rgba(255,255,255,0.05)', padding: '1rem', borderRadius: '8px', lineHeight: '1.5', marginBottom: '1.5rem'}}>
                    <p style={{margin: 0}}>{details.snippet}</p>
                  </div>
                  <a href={details.url} target="_blank" rel="noopener noreferrer" className="btn-primary" style={{display: 'block', textAlign: 'center', textDecoration: 'none'}}>
                    Open Official Source ↗
                  </a>
                </div>
              )}
            </>
          ) : null}
        </div>
      </div>
    </div>
  );
};

export default SourceModal;
