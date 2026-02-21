import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { usersAPI, contentAPI, analyticsAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import './Pages.css';

export default function Dashboard() {
    const { user } = useAuth();
    const [profile, setProfile] = useState(null);
    const [streak, setStreak] = useState([]);
    const [rank, setRank] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadDashboard();
    }, []);

    const loadDashboard = async () => {
        setLoading(true);
        try {
            const [profileData, streakData, rankData] = await Promise.all([
                usersAPI.getProfile(),
                analyticsAPI.getStreak(),
                analyticsAPI.getMyRank(),
            ]);
            setProfile(profileData);
            setStreak(Array.isArray(streakData) ? streakData : []);
            setRank(rankData);
        } catch (err) {
            console.error(err);
        }
        setLoading(false);
    };

    if (loading) {
        return (
            <div className="page">
                <div className="container" style={{ paddingTop: '6rem' }}>
                    <div className="dashboard-skeleton">
                        <div className="skeleton-card" style={{ height: 200 }}></div>
                        <div className="loading-grid" style={{ marginTop: '1.5rem' }}>
                            {[1, 2, 3, 4].map((i) => <div key={i} className="skeleton-card" style={{ height: 120 }}></div>)}
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    const stats = [
        { icon: '🏆', label: 'Total Points', value: profile?.total_points || 0, color: '#f59e0b' },
        { icon: '🔥', label: 'Day Streak', value: profile?.streak_days || 0, color: '#ef4444' },
        { icon: '📊', label: 'Your Rank', value: rank?.rank ? `#${rank.rank}` : '-', color: '#6366f1' },
        { icon: '📈', label: 'Percentile', value: rank?.percentile ? `${rank.percentile}%` : '-', color: '#22c55e' },
    ];

    return (
        <div className="page">
            <div className="container" style={{ paddingTop: '6rem' }}>
                {/* Welcome Header */}
                <div className="dash-welcome">
                    <div className="dash-welcome-left">
                        <div className="dash-avatar">
                            {user?.username?.[0]?.toUpperCase() || 'U'}
                        </div>
                        <div>
                            <h1>Welcome back, <span className="gradient-text">{user?.first_name || user?.username || 'Developer'}</span>!</h1>
                            <p>Keep up the great work. Your consistency will pay off. 💪</p>
                        </div>
                    </div>
                    <div className="dash-experience">
                        <span className="exp-badge">{profile?.experience_level || 'beginner'}</span>
                    </div>
                </div>

                {/* Stats Grid */}
                <div className="stats-grid">
                    {stats.map((stat, i) => (
                        <div key={i} className="stat-card">
                            <div className="stat-icon" style={{ background: `${stat.color}15`, color: stat.color }}>
                                {stat.icon}
                            </div>
                            <div className="stat-info">
                                <span className="stat-value">{stat.value}</span>
                                <span className="stat-label">{stat.label}</span>
                            </div>
                        </div>
                    ))}
                </div>

                {/* Streak Calendar */}
                <div className="dash-section">
                    <h2>🔥 Activity Streak</h2>
                    <div className="streak-grid">
                        {Array.from({ length: 30 }, (_, i) => {
                            const date = new Date();
                            date.setDate(date.getDate() - (29 - i));
                            const dateStr = date.toISOString().split('T')[0];
                            const dayData = streak.find((s) => s.date === dateStr);
                            const intensity = dayData ? Math.min(dayData.questions_solved, 4) : 0;
                            return (
                                <div
                                    key={i}
                                    className={`streak-cell streak-${intensity}`}
                                    title={`${dateStr}: ${dayData?.questions_solved || 0} questions`}
                                ></div>
                            );
                        })}
                    </div>
                    <p className="streak-legend">Less → More activity</p>
                </div>

                {/* Quick Actions */}
                <div className="dash-section">
                    <h2>⚡ Quick Actions</h2>
                    <div className="quick-actions">
                        <Link to="/practice" className="action-card">
                            <span className="action-icon">🧠</span>
                            <h4>Practice Problems</h4>
                            <p>Solve curated questions</p>
                        </Link>
                        <Link to="/courses" className="action-card">
                            <span className="action-icon">📚</span>
                            <h4>Continue Learning</h4>
                            <p>Pick up where you left off</p>
                        </Link>
                        <Link to="/leaderboard" className="action-card">
                            <span className="action-icon">🏆</span>
                            <h4>Leaderboard</h4>
                            <p>Check your ranking</p>
                        </Link>
                        <Link to="/interviews" className="action-card">
                            <span className="action-icon">🎥</span>
                            <h4>Mock Interview</h4>
                            <p>Book a session</p>
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
