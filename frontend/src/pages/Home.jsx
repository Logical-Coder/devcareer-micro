import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Home.css';

export default function Home() {
    const { isAuthenticated } = useAuth();

    const features = [
        { icon: '📚', title: 'Structured Courses', desc: 'Curated learning paths from beginner to advanced with modules, videos, and exercises.' },
        { icon: '🧠', title: 'Practice DSA', desc: 'MCQs, coding problems, and system design questions with auto-scoring.' },
        { icon: '⏱', title: 'Mock Tests', desc: 'Timed assessments simulating real interview conditions with detailed results.' },
        { icon: '🗺️', title: 'Roadmaps', desc: 'Week-by-week career roadmaps for Full Stack, Backend, Frontend, and more.' },
        { icon: '🎥', title: 'Mock Interviews', desc: 'Book 1-on-1 sessions with FAANG mentors and get actionable feedback.' },
        { icon: '🏆', title: 'Leaderboard', desc: 'Compete with thousands of developers. Track your rank and climb the charts.' },
    ];

    const stats = [
        { value: '200+', label: 'Practice Problems' },
        { value: '50+', label: 'Courses & Roadmaps' },
        { value: '100+', label: 'Mock Interviews' },
        { value: '10K+', label: 'Active Developers' },
    ];

    const companies = ['Google', 'Amazon', 'Microsoft', 'Meta', 'Netflix', 'Apple', 'Flipkart', 'Razorpay'];

    return (
        <div className="home">
            {/* Hero Section */}
            <section className="hero">
                <div className="hero-bg">
                    <div className="hero-glow hero-glow-1"></div>
                    <div className="hero-glow hero-glow-2"></div>
                    <div className="hero-grid-pattern"></div>
                </div>
                <div className="hero-content">
                    <div className="hero-badge">🚀 #1 Career Platform for Developers</div>
                    <h1 className="hero-title">
                        Crack Your Dream
                        <span className="hero-gradient"> Tech Interview</span>
                    </h1>
                    <p className="hero-subtitle">
                        Master DSA, System Design & Web Development with structured courses,
                        timed tests, mock interviews, and a thriving developer community.
                    </p>
                    <div className="hero-actions">
                        {isAuthenticated ? (
                            <Link to="/dashboard" className="btn btn-primary btn-lg">
                                Go to Dashboard →
                            </Link>
                        ) : (
                            <>
                                <Link to="/register" className="btn btn-primary btn-lg">
                                    Start Learning Free →
                                </Link>
                                <Link to="/courses" className="btn btn-outline btn-lg">
                                    Browse Courses
                                </Link>
                            </>
                        )}
                    </div>
                    <div className="hero-stats">
                        {stats.map((stat, i) => (
                            <div key={i} className="hero-stat">
                                <span className="hero-stat-value">{stat.value}</span>
                                <span className="hero-stat-label">{stat.label}</span>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Companies Section */}
            <section className="companies-section">
                <div className="container">
                    <p className="companies-label">Prepare for top companies</p>
                    <div className="companies-grid">
                        {companies.map((company, i) => (
                            <div key={i} className="company-chip">{company}</div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section className="features-section">
                <div className="container">
                    <div className="section-header">
                        <span className="section-badge">Features</span>
                        <h2 className="section-title">Everything You Need to <span className="gradient-text">Level Up</span></h2>
                        <p className="section-subtitle">A complete toolkit designed for developers who are serious about their career growth.</p>
                    </div>
                    <div className="features-grid">
                        {features.map((feat, i) => (
                            <div key={i} className="feature-card" style={{ animationDelay: `${i * 0.1}s` }}>
                                <div className="feature-icon">{feat.icon}</div>
                                <h3>{feat.title}</h3>
                                <p>{feat.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* How It Works */}
            <section className="how-section">
                <div className="container">
                    <div className="section-header">
                        <span className="section-badge">Process</span>
                        <h2 className="section-title">How It <span className="gradient-text">Works</span></h2>
                    </div>
                    <div className="steps-grid">
                        {[
                            { step: '01', title: 'Pick a Roadmap', desc: 'Choose your career path — Full Stack, Backend, DSA, or System Design.' },
                            { step: '02', title: 'Learn & Practice', desc: 'Go through courses, solve problems, take tests, and build projects.' },
                            { step: '03', title: 'Mock Interviews', desc: 'Book sessions with industry mentors and get real interview experience.' },
                            { step: '04', title: 'Land Your Dream Job', desc: 'Apply with confidence. Your progress and certificates speak for you.' },
                        ].map((item, i) => (
                            <div key={i} className="step-card">
                                <div className="step-number">{item.step}</div>
                                <h3>{item.title}</h3>
                                <p>{item.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="cta-section">
                <div className="container">
                    <div className="cta-card">
                        <div className="cta-glow"></div>
                        <h2>Ready to Elevate Your Career?</h2>
                        <p>Join thousands of developers who are preparing smarter, not harder.</p>
                        <Link to="/register" className="btn btn-primary btn-lg">
                            Get Started — It's Free ⚡
                        </Link>
                    </div>
                </div>
            </section>
        </div>
    );
}
