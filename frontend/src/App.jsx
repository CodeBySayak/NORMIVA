import { useState, useEffect, useRef } from 'react';
import './index.css';
import { useTranslation } from './i18n';
import Header from './components/Header';
import ChatInterface from './components/ChatInterface';
import StandardFinder from './components/StandardFinder';
import CertificationAssistant from './components/CertificationAssistant';
import Cursor from './components/Cursor';
import NormivaLogo from './components/NormivaLogo';
import ParticleDust from './components/ParticleDust';
import TeamSection from './components/TeamSection';
import Footer from './components/Footer';
import AuthModal from './components/AuthModal';
import Sidebar from './components/Sidebar';

function CinematicBackground() {
  return (
    <>
      <div className="video-background" aria-hidden="true">
        <video autoPlay muted loop playsInline>
          <source src="/normiva-background.mp4" type="video/mp4" />
        </video>
      </div>
      <div className="readability-overlay" />
      <div className="ambient-glow" />
      <div className="ambient-glow secondary" />
      <ParticleDust />
    </>
  );
}

function App() {
  const [showSplash, setShowSplash] = useState(true);
  const [activeTab, setActiveTab] = useState('chat'); // 'chat', 'finder', or 'certification'
  const [language, setLanguage] = useState(() => localStorage.getItem('normiva_lang') || 'auto');
  
  useEffect(() => {
    // 7 second splash screen
    const timer = setTimeout(() => {
      setShowSplash(false);
    }, 7000);
    return () => clearTimeout(timer);
  }, []);
  
  useEffect(() => {
    localStorage.setItem('normiva_lang', language);
  }, [language]);
  
  // Auth & History State
  const [user, setUser] = useState(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [guestMessageCount, setGuestMessageCount] = useState(0);
  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(null);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const token = localStorage.getItem('normiva_token');
        const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
        const res = await fetch('http://localhost:8000/api/auth/me', { headers, credentials: 'include' });
        const data = await res.json();
        if (data.success) {
          setUser(data.user);
          fetchConversations();
        }
      } catch (err) {}
    };
    checkAuth();
  }, []);

  const fetchConversations = async () => {
    try {
      const token = localStorage.getItem('normiva_token');
      const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
      const res = await fetch('http://localhost:8000/api/history/conversations', { headers, credentials: 'include' });
      const data = await res.json();
      if (data.success) {
        setConversations(data.conversations);
      }
    } catch (err) {}
  };

  const loadConversation = async (id) => {
    try {
      const token = localStorage.getItem('normiva_token');
      const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
      const res = await fetch(`http://localhost:8000/api/history/conversations/${id}/messages`, { headers, credentials: 'include' });
      const data = await res.json();
      if (data.success) {
        setActiveConversationId(id);
        const mappedMessages = data.messages.map(m => ({
          id: m.id,
          role: m.role,
          content: m.content
        }));
        setMessages(mappedMessages);
        setActiveTab('chat');
      }
    } catch (err) {}
  };

  const handleLogout = async () => {
    try {
      const token = localStorage.getItem('normiva_token');
      const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
      await fetch('http://localhost:8000/api/auth/logout', { method: 'POST', headers, credentials: 'include' });
      localStorage.removeItem('normiva_token');
      setUser(null);
      setConversations([]);
      setActiveConversationId(null);
      setMessages([]);
      setGuestMessageCount(0);
    } catch (err) {}
  };

  const handleNewChat = () => {
    setActiveConversationId(null);
    setMessages([]);
    setActiveTab('chat');
  };

  const handleAuthSuccess = (data) => {
    setUser(data.user);
    if (data.token) {
      localStorage.setItem('normiva_token', data.token);
    }
    setShowAuthModal(false);
    fetchConversations();
  };
  
  // Chat State
  const [messages, setMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [isChatLoading, setIsChatLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Finder State
  const [finderQuery, setFinderQuery] = useState('');
  const [finderResults, setFinderResults] = useState([]);
  const [isFinderLoading, setIsFinderLoading] = useState(false);
  const [selectedStandard, setSelectedStandard] = useState(null);

  // General State
  const [backendStatus, setBackendStatus] = useState('checking');

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    if (activeTab === 'chat') {
      scrollToBottom();
    }
  }, [messages, activeTab]);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/health');
        if (response.ok) {
          setBackendStatus('online');
        } else {
          setBackendStatus('offline');
        }
      } catch (error) {
        setBackendStatus('offline');
      }
    };
    checkHealth();
  }, []);


  const handleChatSend = async (e) => {
    if (e) e.preventDefault();
    if (!chatInput.trim() || isChatLoading) return;

    if (!user && guestMessageCount >= 1) {
      setShowAuthModal(true);
      return;
    }
    
    if (!user) {
      setGuestMessageCount(prev => prev + 1);
    }

    const userMessage = chatInput;
    setMessages(prev => [...prev, { id: Date.now(), role: 'user', content: userMessage }]);
    setChatInput('');
    setIsChatLoading(true);

    try {
      const token = localStorage.getItem('normiva_token');
      const headers = { 'Content-Type': 'application/json' };
      if (token) headers['Authorization'] = `Bearer ${token}`;
      
      const response = await fetch('http://localhost:8000/api/ollama/chat', {
        method: 'POST',
        headers,
        credentials: 'include',
        body: JSON.stringify({ 
          message: userMessage, 
          language,
          conversation_id: activeConversationId || null
        })
      });
      
      const data = await response.json();
      
      if (data.success) {
        if (data.conversation_id && !activeConversationId) {
            setActiveConversationId(data.conversation_id);
            fetchConversations();
        }
        setMessages(prev => [...prev, { 
          id: Date.now() + 1, 
          role: 'assistant', 
          type: data.type,
          content: data.reply,
          sources: data.sources,
          standard_results: data.standard_results,
          official_links: data.official_links
        }]);
      } else {
        setMessages(prev => [...prev, { id: Date.now() + 1, role: 'assistant', content: `Error: ${data.message || 'Failed to get response'}` }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, { id: Date.now() + 1, role: 'assistant', content: 'Error: Could not connect to the backend.' }]);
    } finally {
      setIsChatLoading(false);
    }
  };

  const handleFinderSearch = async (e, exampleQuery = null) => {
    if (e) e.preventDefault();
    const queryToSearch = exampleQuery || finderQuery;
    if (!queryToSearch.trim() || isFinderLoading) return;
    
    if (exampleQuery) setFinderQuery(exampleQuery);
    
    setIsFinderLoading(true);
    setFinderResults([]);
    setSelectedStandard(null);

    try {
      const response = await fetch('http://localhost:8000/api/standards/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: queryToSearch, language })
      });
      
      const data = await response.json();
      if (data.success) {
        setFinderResults(data.results);
      }
    } catch (error) {
      console.error(error);
    } finally {
      setIsFinderLoading(false);
    }
  };

  if (showSplash) {
    return (
      <>
        <Cursor />
        <CinematicBackground />
        <div style={{ height: '100vh', width: '100vw', display: 'flex', justifyContent: 'center', alignItems: 'center', position: 'relative', zIndex: 100 }}>
          <img src="/logo.png" alt="NORMIVA Logo" style={{ maxWidth: '80%', maxHeight: '80%', objectFit: 'contain', animation: 'fadeIn 1s ease-in' }} />
        </div>
      </>
    );
  }

  return (
    <div style={{ position: 'relative', width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Cursor />
      <CinematicBackground />
      
      <Header 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
        backendStatus={backendStatus} 
        language={language}
        setLanguage={setLanguage}
        user={user}
        onLoginClick={() => setShowAuthModal(true)}
      />
      
      <div style={{display: 'flex', flex: 1, overflow: 'hidden', zIndex: 10}}>
        {user && (
          <Sidebar 
            user={user} 
            conversations={conversations} 
            activeConversationId={activeConversationId} 
            loadConversation={loadConversation} 
            onLogout={handleLogout} 
            onNewChat={handleNewChat} 
          />
        )}
        
        <div className="app-container" style={{ width: '100%', maxWidth: '1200px', margin: '0 auto', display: 'flex', flexDirection: 'column', flex: 1, overflowY: 'auto' }}>

        <div style={{ flex: '1 0 auto', display: 'flex', flexDirection: 'column' }}>
          {activeTab === 'chat' && (
            <ChatInterface 
              messages={messages}
              chatInput={chatInput}
              setChatInput={setChatInput}
              handleChatSend={handleChatSend}
              isChatLoading={isChatLoading}
              messagesEndRef={messagesEndRef}
              setActiveTab={setActiveTab}
              setSelectedStandard={setSelectedStandard}
              language={language}
            />
          )}

          {activeTab === 'finder' && (
            <StandardFinder 
              finderQuery={finderQuery}
              setFinderQuery={setFinderQuery}
              handleFinderSearch={handleFinderSearch}
              isFinderLoading={isFinderLoading}
              finderResults={finderResults}
              selectedStandard={selectedStandard}
              setSelectedStandard={setSelectedStandard}
              language={language}
            />
          )}

          {activeTab === 'certification' && (
            <CertificationAssistant 
              setActiveTab={setActiveTab}
              setChatInput={setChatInput}
              language={language}
            />
          )}
        </div>

        <TeamSection />
        <Footer />
        </div>
      </div>
      
      {showAuthModal && (
        <AuthModal 
          onClose={() => setShowAuthModal(false)} 
          onAuthSuccess={handleAuthSuccess} 
        />
      )}
    </div>
  );
}

export default App;
