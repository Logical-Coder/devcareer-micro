import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Navbar.css';

export default function Navbar() {
    const { user, isAuthenticated, logout } = useAuth();
    const location = useLocation();
    const navigate = useNavigate();

    const handleLogout = async () => {
        await logout();
        navigate('/');
    };

    const isActive = (path) => location.pathname === path || location.pathname.startsWith(path + '/');

    return (
        <nav className="navbar">
            <div className="navbar-container">
                <Link to="/" className="navbar-brand">
                    <span className="brand-icon">⚡</span>
                    <span className="brand-text">Dev<span className="brand-highlight">Elevate</span></span>
                </Link>

                <div className="navbar-links">
                    <Link to="/courses" className={`nav-link ${isActive('/courses') ? 'active' : ''}`}>
                        <span className="nav-icon">📚</span> Courses
                    </Link>
                    <Link to="/practice" className={`nav-link ${isActive('/practice') ? 'active' : ''}`}>
                        <span className="nav-icon">🧠</span> Practice
                    </Link>
                    <Link to="/roadmaps" className={`nav-link ${isActive('/roadmaps') ? 'active' : ''}`}>
                        <span className="nav-icon">🗺️</span> Roadmaps
                    </Link>
                    <Link to="/leaderboard" className={`nav-link ${isActive('/leaderboard') ? 'active' : ''}`}>
                        <span className="nav-icon">🏆</span> Leaderboard
                    </Link>
                    <Link to="/interviews" className={`nav-link ${isActive('/interviews') ? 'active' : ''}`}>
                        <span className="nav-icon">🎥</span> Interviews
                    </Link>
                    <Link to="/pricing" className={`nav-link ${isActive('/pricing') ? 'active' : ''}`}>
                        <span className="nav-icon">💎</span> Pricing
                    </Link>
                </div>

                <div className="navbar-actions">
                    {isAuthenticated ? (
                        <div className="user-menu">
                            <Link to="/dashboard" className="nav-btn nav-btn-ghost">
                                <span className="user-avatar">{user?.username?.[0]?.toUpperCase() || 'U'}</span>
                                Dashboard
                            </Link>
                            <button onClick={handleLogout} className="nav-btn nav-btn-outline">Logout</button>
                        </div>
                    ) : (
                        <div className="auth-buttons">
                            <Link to="/login" className="nav-btn nav-btn-ghost">Login</Link>
                            <Link to="/register" className="nav-btn nav-btn-primary">Get Started</Link>
                        </div>
                    )}
                </div>
            </div>
        </nav>
    );
}
