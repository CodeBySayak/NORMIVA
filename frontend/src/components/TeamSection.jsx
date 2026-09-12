import React from 'react';

const teamMembers = [
  {
    name: "Sayak Ghosh",
    role: "Project Lead & AI/ML Developer",
    image: "/assets/team/sayak-ghosh.jpg"
  },
  {
    name: "Prateek Deep Das",
    role: "Backend & AI Integration",
    image: "/assets/team/prateek-deep-das.jpg"
  },
  {
    name: "Priti Bera",
    role: "Frontend & UI/UX",
    image: "/assets/team/priti-bera.jpg"
  },
  {
    name: "Vinay Kumar",
    role: "Full-Stack Development",
    image: "/assets/team/vinay-kumar.jpg"
  },
  {
    name: "Sujith",
    role: "RAG & Knowledge Systems",
    image: "/assets/team/sujith.jpg"
  },
  {
    name: "Rudranil Acharjee",
    role: "Frontend & System Integration",
    image: "/assets/team/rudranil-acharjee.jpg"
  }
];

const TeamSection = () => {
  return (
    <section className="team-section fade-in">
      <div className="team-container">
        <div className="team-header text-center">
          <h2>THE TEAM BEHIND NORMIVA</h2>
          <p>Built with curiosity, collaboration and a vision to simplify access to Indian Standards and BIS services.</p>
        </div>

        <div className="team-grid">
          {teamMembers.map((member, index) => (
            <div 
              key={member.name} 
              className="team-card" 
              style={{ animationDelay: `${index * 150}ms` }}
            >
              <div className="team-portrait-wrapper">
                <img src={member.image} alt={member.name} className="team-portrait" />
              </div>
              <div className="team-info">
                <h3 className="team-name">{member.name}</h3>
                <p className="team-role">{member.role}</p>
              </div>
            </div>
          ))}
        </div>

        <div className="sih-statement text-center">
          <p className="sih-primary">Developed as part of the Smart India Hackathon (SIH) 2026.</p>
          <p className="sih-secondary">
            NORMIVA is a student-built technology solution designed to simplify discovery of Indian Standards and navigation of BIS services through AI-powered, source-grounded assistance.
          </p>
        </div>

        <div className="disclaimer-statement text-center">
          <p>
            <strong>Disclaimer:</strong> NORMIVA is an independent student project developed as part of Smart India Hackathon (SIH) 2026. It is not an official website, application or service of the Bureau of Indian Standards (BIS), Ministry of Consumer Affairs, Food & Public Distribution, or the Government of India. Information provided by NORMIVA is intended for informational and navigation purposes and should be verified against official BIS sources.
          </p>
          <p style={{marginTop: '0.5rem'}}>
            <em>NORMIVA helps users navigate information; official BIS sources remain authoritative.</em>
          </p>
        </div>
      </div>
    </section>
  );
};

export default TeamSection;
