import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Auth.css';

export default function Login() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const { login, loading } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        const result = await login(email, password);
        if (result.ok) {
            navigate('/dashboard');
        } else {
            setError(result.data?.error || result.data?.detail || 'Login failed. Check your credentials.');
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-bg">
                <div className="auth-glow"></div>
            </div>
            <div className="auth-card">
                <div className="auth-header">
                    <Link to="/" className="auth-logo">⚡ Dev<span>Elevate</span></Link>
                    <h1>Welcome Back</h1>
                    <p>Sign in to continue your journey</p>
                </div>

                {error && <div className="auth-error">{error}</div>}

                <form onSubmit={handleSubmit} className="auth-form">
                    <div className="form-group">
                        <label>Email</label>
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="you@example.com"
                            required
                            id="login-email"
                        />
                    </div>
                    <div className="form-group">
                        <label>Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="••••••••"
                            required
                            id="login-password"
                        />
                    </div>
                    <button type="submit" className="btn btn-primary btn-block" disabled={loading} id="login-submit">
                        {loading ? 'Signing in...' : 'Sign In'}
                    </button>
                </form>

                <div className="auth-footer">
                    Don't have an account? <Link to="/register">Sign up</Link>
                </div>

                <div className="auth-demo">
                    <p>Demo Accounts:</p>
                    <button onClick={() => { setEmail('admin@devevate.com'); setPassword('admin123'); }} className="demo-btn">
                        Admin
                    </button>
                    <button onClick={() => { setEmail('dev1@test.com'); setPassword('test123'); }} className="demo-btn">
                        Developer
                    </button>
                </div>
            </div>
        </div>
    );
}
