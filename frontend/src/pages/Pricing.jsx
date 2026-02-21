import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { paymentsAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import './Pages.css';

export default function Pricing() {
    const [plans, setPlans] = useState([]);
    const [loading, setLoading] = useState(true);
    const { isAuthenticated } = useAuth();

    useEffect(() => {
        paymentsAPI.getPlans().then((data) => {
            setPlans(Array.isArray(data) ? data : []);
            setLoading(false);
        });
    }, []);

    const planIcons = ['🚀', '⚡', '👑'];
    const planColors = ['#3b82f6', '#8b5cf6', '#f59e0b'];

    return (
        <div className="page">
            <div className="page-header">
                <div className="page-header-content">
                    <span className="section-badge">Pricing</span>
                    <h1>Choose Your <span className="gradient-text">Plan</span></h1>
                    <p>Start free. Upgrade when you're ready for unlimited access and premium features.</p>
                </div>
            </div>

            <div className="container">
                {loading ? (
                    <div className="loading-grid">
                        {[1, 2, 3].map((i) => <div key={i} className="skeleton-card" style={{ height: 400 }}></div>)}
                    </div>
                ) : (
                    <div className="pricing-grid">
                        {plans.map((plan, i) => (
                            <div key={plan.id} className={`pricing-card ${i === 1 ? 'popular' : ''}`}>
                                {i === 1 && <div className="popular-badge">⭐ Most Popular</div>}
                                <div className="pricing-icon" style={{ background: `${planColors[i]}15`, color: planColors[i] }}>
                                    {planIcons[i]}
                                </div>
                                <h3 className="pricing-name">{plan.name}</h3>
                                <div className="pricing-price">
                                    <span className="price-currency">₹</span>
                                    <span className="price-amount">{plan.price}</span>
                                    <span className="price-period">/{plan.duration}</span>
                                </div>
                                <ul className="pricing-features">
                                    {plan.features?.map((feat, fi) => (
                                        <li key={fi}>
                                            <span className="check">✓</span>
                                            {feat}
                                        </li>
                                    ))}
                                </ul>
                                {isAuthenticated ? (
                                    <button className={`btn btn-block ${i === 1 ? 'btn-primary' : 'btn-outline'}`}>
                                        Subscribe
                                    </button>
                                ) : (
                                    <Link to="/register" className={`btn btn-block ${i === 1 ? 'btn-primary' : 'btn-outline'}`}>
                                        Get Started
                                    </Link>
                                )}
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
