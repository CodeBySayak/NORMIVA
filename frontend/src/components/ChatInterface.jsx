import React, { useState, useEffect, useRef } from 'react';
import { useTranslation } from '../i18n';
import SourceModal from './SourceModal';

const TypingIndicator = ({ t }) => (
  <div className="message assistant fade-in">
    <div className="message-content typing-content">
      <span>{t('chat.typing')}</span>
      <span className="dot-pulse">
        <span>.</span><span>.</span><span>.</span>
      </span>
    </div>
  </div>
);

const ChatInterface = ({ messages, chatInput, setChatInput, handleChatSend, isChatLoading, messagesEndRef, setActiveTab, setSelectedStandard, language }) => {
  const t = useTranslation(language);
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(true);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [speakingMsgId, setSpeakingMsgId] = useState(null);
  const [selectedSource, setSelectedSource] = useState(null);
  const recognitionRef = useRef(null);

  const finalTranscriptRef = useRef('');

  // Cancel speech on unmount or when messages change (conversation switch)
  useEffect(() => {
    return () => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, [messages]);

  useEffect(() => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      setSpeechSupported(false);
    } else {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = true;
      recognitionRef.current.interimResults = true;
      
      recognitionRef.current.onresult = (event) => {
        let interimTranscript = '';
        let finalTranscriptChunk = '';
        
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          if (event.results[i].isFinal) {
            finalTranscriptChunk += event.results[i][0].transcript;
          } else {
            interimTranscript += event.results[i][0].transcript;
          }
        }
        
        if (finalTranscriptChunk) {
            finalTranscriptRef.current += finalTranscriptChunk + ' ';
        }
        
        // Update input immediately with final + current interim
        setChatInput(finalTranscriptRef.current + interimTranscript);
      };

      recognitionRef.current.onerror = (event) => {
        console.error("Speech recognition error:", event.error);
        if (event.error !== 'no-speech') {
            setIsListening(false);
        }
      };

      recognitionRef.current.onend = () => {
        // Only stop listening if we were actively listening (handles auto-stops)
        if (isListening) {
             recognitionRef.current.start();
        }
      };
    }
  }, [setChatInput, isListening]);

  const mapLangToBCP47 = (lang) => {
    const map = {
      'en': 'en-IN',
      'hi': 'hi-IN',
      'bn': 'bn-IN',
      'ta': 'ta-IN',
      'te': 'te-IN',
      'mr': 'mr-IN',
      'auto': navigator.language || 'en-IN'
    };
    return map[lang] || 'en-IN';
  };

  const toggleListening = () => {
    if (!speechSupported) {
        alert("Voice input isn't supported in this browser. Please type your query.");
        return;
    }
    
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      recognitionRef.current.lang = mapLangToBCP47(language);
      finalTranscriptRef.current = '';
      recognitionRef.current.start();
      setIsListening(true);
      setChatInput(''); // clear existing to prepare for voice
    }
  };

  const stripMarkdownAndTags = (text) => {
    let clean = text.replace(/\[.*?\]/g, ''); // Remove [BIS DATABASE] etc.
    clean = clean.replace(/---.*?---/g, ''); // Remove separators
    clean = clean.replace(/http[s]?:\/\/\S+/g, ''); // Remove URLs
    clean = clean.replace(/[*#]/g, ''); // Remove markdown bold/headings
    return clean;
  };

  const handleSpeak = (text, msgId) => {
    if (!('speechSynthesis' in window)) return;
    
    window.speechSynthesis.cancel(); // Stop any ongoing speech
    
    const cleanText = stripMarkdownAndTags(text);
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.lang = mapLangToBCP47(language);
    
    utterance.onstart = () => {
        setIsSpeaking(true);
        setSpeakingMsgId(msgId);
    };
    utterance.onend = () => {
        setIsSpeaking(false);
        setSpeakingMsgId(null);
    };
    utterance.onerror = () => {
        setIsSpeaking(false);
        setSpeakingMsgId(null);
    };
    
    window.speechSynthesis.speak(utterance);
  };

  const handleStopSpeak = () => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsSpeaking(false);
    setSpeakingMsgId(null);
  };

  return (
    <>
      <main className="chat-container">
        {messages.length === 0 ? (
          <div className="empty-state fade-in">
            <h2>{t('chat.welcome')}</h2>
            <p>{t('chat.subtitle')}</p>
          </div>
        ) : (
          messages.map((msg) => (
            <div key={msg.id} className={`message ${msg.role}`}>
              <div className={`message-content ${msg.role === 'assistant' ? 'glass-card' : ''}`}>
                
                {msg.role === 'assistant' && (
                  <div className="tts-controls" style={{display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem'}}>
                    {speakingMsgId === msg.id ? (
                      <>
                        <span style={{fontSize: '0.85rem', color: 'var(--accent-saffron)'}}>🔊 Speaking...</span>
                        <button 
                          onClick={handleStopSpeak}
                          className="tts-btn active"
                          aria-label="Stop speaking"
                          title="Stop speaking"
                          style={{background: 'rgba(239, 68, 68, 0.2)', color: '#ef4444', padding: '0.2rem 0.5rem', borderRadius: '4px', border: '1px solid #ef4444', fontSize: '0.8rem', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '0.25rem'}}
                        >
                          ■ Stop
                        </button>
                      </>
                    ) : (
                      <button 
                        onClick={() => handleSpeak(msg.content, msg.id)}
                        className="tts-btn"
                        aria-label="Read response aloud"
                        title="Read response aloud"
                        style={{background: 'none', border: 'none', cursor: 'pointer', fontSize: '1.2rem', padding: 0}}
                      >
                        🔊
                      </button>
                    )}
                  </div>
                )}

                <div style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</div>
                
                {msg.sources && msg.sources.length > 0 && (
                  <div className="source-section">
                    <div className="source-header">
                      <span>📚</span> {t('chat.sources')}
                    </div>
                    <ul className="source-list">
                      {msg.sources.map((source, idx) => (
                        <li key={idx} className="source-item interactive" onClick={() => setSelectedSource(source)}>
                          {source.source_type === 'BIS_STANDARD' ? (
                            <>
                              <div className="source-title tech-font">
                                {source.is_number}
                                {source.verification_status === 'VERIFIED' && <span style={{marginLeft: '0.5rem', color: '#22c55e', fontSize: '0.9rem'}} title="Verified BIS Standard">✓</span>}
                              </div>
                              <div style={{fontWeight: 'bold', margin: '0.25rem 0', fontSize: '0.9rem'}}>{source.title}</div>
                              <div className="source-label" style={{fontSize: '0.8rem', color: source.verification_status === 'VERIFIED' ? '#22c55e' : 'var(--text-secondary)', display: 'flex', justifyContent: 'space-between'}}>
                                <span>{source.verification_status === 'VERIFIED' ? '✓ VERIFIED BIS' : source.label}</span>
                                <span>→</span>
                              </div>
                            </>
                          ) : source.source_type === 'CERTIFICATION' ? (
                            <>
                              <div className="source-title">{source.question || source.source}</div>
                              <div className="source-label" style={{fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'flex', justifyContent: 'space-between', marginTop: '0.25rem'}}>
                                <span>{source.label}</span>
                                <span>→</span>
                              </div>
                            </>
                          ) : source.source_type === 'RAG_DOCUMENT' ? (
                            <>
                              <div className="source-title tech-font">{source.is_number || source.document_name}</div>
                              <div style={{margin: '0.25rem 0', fontSize: '0.85rem'}}>{source.section_clause} • Page {source.page_number}</div>
                              <div className="source-label" style={{fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'flex', justifyContent: 'space-between'}}>
                                <span>{source.label}</span>
                                <span>→</span>
                              </div>
                            </>
                          ) : (
                            <>
                              <div className="source-title">{source.title || source.source}</div>
                              <div className="source-label" style={{fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'flex', justifyContent: 'space-between', marginTop: '0.25rem'}}>
                                <span>{source.label || 'SOURCE'}</span>
                                <span>→</span>
                              </div>
                            </>
                          )}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                
                {msg.type === 'standard_discovery' && msg.standard_results && msg.standard_results.length > 0 && (
                  <div className="standard-results-list">
                    {msg.standard_results.map(res => (
                      <div key={res.id} className="standard-result-card dark-feature-card" style={{padding: '1rem'}}>
                        <div className="standard-is-number tech-font">[ {res.is_number} ]</div>
                        <div className="standard-title">{res.title}</div>
                        <div className="standard-meta">
                            {res.department} • {res.type_of_standard}
                        </div>
                        <button 
                            onClick={() => { setActiveTab('finder'); setSelectedStandard(res); }}
                            className="view-details-btn">
                            {t('chat.viewDetails')}
                        </button>
                      </div>
                    ))}
                    <div className="source-footnote">Source: BIS Standard Metadata</div>
                  </div>
                )}
                
                {msg.type === 'certification_assistance' && msg.official_links && msg.official_links.length > 0 && (
                  <div className="official-links-section">
                    <div className="source-header">
                      <span>🔗</span> {t('chat.official')}
                    </div>
                    <div className="links-row">
                      {msg.official_links.map((link, idx) => (
                        <a key={idx} href={link.url} target="_blank" rel="noopener noreferrer" className="official-link">
                          {link.text}
                          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{marginLeft: '0.25rem'}}>
                            <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path>
                            <polyline points="15 3 21 3 21 9"></polyline>
                            <line x1="10" y1="14" x2="21" y2="3"></line>
                          </svg>
                        </a>
                      ))}
                    </div>
                  </div>
                )}
                
                {msg.type === 'web_fallback' && (
                  <div className="web-fallback-section dark-feature-card" style={{marginTop: '1rem', padding: '1rem', border: '1px solid #4a90e2', borderRadius: '8px'}}>
                    <div className="source-header" style={{color: '#4a90e2', fontWeight: 'bold', marginBottom: '0.5rem'}}>
                      <span>🌐</span> WEB KNOWLEDGE FALLBACK
                    </div>
                    <p style={{fontSize: '0.9rem', marginBottom: '1rem'}}>
                      No sufficiently relevant information was found in NORMIVA's current BIS knowledge base. Based on publicly available sources:
                    </p>
                    {msg.web_sources && msg.web_sources.length > 0 && (
                      <div className="web-sources-list">
                        <div className="source-header" style={{marginTop: '1rem', marginBottom: '0.5rem', fontSize: '0.9rem', fontWeight: 'bold', textTransform: 'uppercase'}}>
                          SOURCES
                        </div>
                        <ul className="source-list" style={{listStyleType: 'none', padding: 0}}>
                          {msg.web_sources.map((source, idx) => (
                            <li key={idx} className="source-item interactive" onClick={() => setSelectedSource(source)} style={{background: 'rgba(255,255,255,0.05)', padding: '0.75rem', borderRadius: '4px', marginBottom: '0.5rem'}}>
                              <div className="source-title" style={{fontWeight: 'bold', fontSize: '0.85rem', color: source.type.includes('BIS') || source.type.includes('GOVERNMENT') ? '#4ade80' : '#fb923c'}}>
                                {source.type}
                              </div>
                              <div style={{fontWeight: 'bold', margin: '0.25rem 0'}}>{source.title}</div>
                              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.85rem', color: '#a1a1aa'}}>
                                <span>{source.domain}</span>
                                <span>View Details →</span>
                              </div>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    <div style={{marginTop: '1rem', fontSize: '0.8rem', color: '#fbbf24', display: 'flex', alignItems: 'center', gap: '0.5rem'}}>
                      <span>⚠</span> Web-derived information - not verified BIS knowledge
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
        {isChatLoading && <TypingIndicator t={t} />}
        <div ref={messagesEndRef} />
      </main>

      <div className="input-area">
        <form className="input-wrapper" onSubmit={handleChatSend}>
          <input
            type="text"
            className={`chat-input ${isListening ? 'listening' : ''}`}
            placeholder={isListening ? "Listening... speak your question" : t('chat.placeholder')}
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            disabled={isChatLoading}
          />
          {speechSupported && (
            <button 
                type="button" 
                className={`btn-mic ${isListening ? 'active' : ''}`}
                onClick={toggleListening}
                aria-label={isListening ? "Stop listening" : "Speak your question"}
                title="Speak your question"
                disabled={isChatLoading}
            >
              🎙️
            </button>
          )}
          <button type="submit" className="btn-primary" aria-label="Send message" disabled={isChatLoading || (!chatInput.trim() && !isListening)} style={{width: '3.5rem', height: '3.5rem', padding: 0, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </form>
      </div>
      
      {selectedSource && (
        <SourceModal 
          source={selectedSource} 
          onClose={() => setSelectedSource(null)}
          onOpenStandardFinder={(standard) => {
            setActiveTab('finder');
            setSelectedStandard(standard);
          }}
        />
      )}
    </>
  );
};

export default ChatInterface;
