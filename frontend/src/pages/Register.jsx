import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Auth.css';

export default function Register() {
    const [form, setForm] = useState({ username: '', email: '', first_name: '', last_name: '', password: '', password_confirm: '' });
    const [error, setError] = useState('');
    const { register, loading } = useAuth();
    const navigate = useNavigate();

    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        if (form.password !== form.password_confirm) {
            setError('Passwords do not match.');
            return;
        }
        const result = await register(form);
        if (result.ok) {
            navigate('/dashboard');
        } else {
            const errors = result.data;
            const firstError = Object.values(errors).flat()[0];
            setError(typeof firstError === 'string' ? firstError : 'Registration failed.');
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-bg">
                <div className="auth-glow"></div>
            </div>
            <div className="auth-card auth-card-wide">
                <div className="auth-header">
                    <Link to="/" className="auth-logo">⚡ Dev<span>Elevate</span></Link>
                    <h1>Create Account</h1>
                    <p>Start your developer career journey today</p>
                </div>

                {error && <div className="auth-error">{error}</div>}

                <form onSubmit={handleSubmit} className="auth-form">
                    <div className="form-row">
                        <div className="form-group">
                            <label>First Name</label>
                            <input name="first_name" value={form.first_name} onChange={handleChange} placeholder="John" required id="register-first-name" />
                        </div>
                        <div className="form-group">
                            <label>Last Name</label>
                            <input name="last_name" value={form.last_name} onChange={handleChange} placeholder="Doe" required id="register-last-name" />
                        </div>
                    </div>
                    <div className="form-group">
                        <label>Username</label>
                        <input name="username" value={form.username} onChange={handleChange} placeholder="johndoe" required id="register-username" />
                    </div>
                    <div className="form-group">
                        <label>Email</label>
                        <input name="email" type="email" value={form.email} onChange={handleChange} placeholder="john@example.com" required id="register-email" />
                    </div>
                    <div className="form-row">
                        <div className="form-group">
                            <label>Password</label>
                            <input name="password" type="password" value={form.password} onChange={handleChange} placeholder="••••••••" required id="register-password" />
                        </div>
                        <div className="form-group">
                            <label>Confirm Password</label>
                            <input name="password_confirm" type="password" value={form.password_confirm} onChange={handleChange} placeholder="••••••••" required id="register-confirm" />
                        </div>
                    </div>
                    <button type="submit" className="btn btn-primary btn-block" disabled={loading} id="register-submit">
                        {loading ? 'Creating Account...' : 'Create Account'}
                    </button>
                </form>

                <div className="auth-footer">
                    Already have an account? <Link to="/login">Sign in</Link>
                </div>
            </div>
        </div>
    );
}
