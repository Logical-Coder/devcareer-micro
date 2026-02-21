import { Link } from 'react-router-dom';
import './Footer.css';

export default function Footer() {
    return (
        <footer className="footer">
            <div className="footer-container">
                <div className="footer-grid">
                    <div className="footer-brand">
                        <Link to="/" className="footer-logo">
                            <span>⚡</span> Dev<span className="brand-highlight">Elevate</span>
                        </Link>
                        <p className="footer-tagline">Elevate your career, one question at a time.</p>
                        <div className="footer-social">
                            <a href="#" className="social-link">GitHub</a>
                            <a href="#" className="social-link">Twitter</a>
                            <a href="#" className="social-link">LinkedIn</a>
                        </div>
                    </div>

                    <div className="footer-col">
                        <h4>Platform</h4>
                        <Link to="/courses">Courses</Link>
                        <Link to="/practice">Practice</Link>
                        <Link to="/roadmaps">Roadmaps</Link>
                        <Link to="/leaderboard">Leaderboard</Link>
                    </div>

                    <div className="footer-col">
                        <h4>Resources</h4>
                        <Link to="/interviews">Mock Interviews</Link>
                        <Link to="/pricing">Pricing</Link>
                        <a href="#">Blog</a>
                        <a href="#">Community</a>
                    </div>

                    <div className="footer-col">
                        <h4>Company</h4>
                        <a href="#">About</a>
                        <a href="#">Careers</a>
                        <a href="#">Contact</a>
                        <a href="#">Privacy Policy</a>
                    </div>
                </div>

                <div className="footer-bottom">
                    <p>© 2026 DevElevate. Built with ❤️ for Indian developers.</p>
                </div>
            </div>
        </footer>
    );
}
