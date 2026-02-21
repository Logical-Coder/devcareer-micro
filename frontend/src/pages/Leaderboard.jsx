import { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import './Pages.css';

export default function Leaderboard() {
    const [leaders, setLeaders] = useState([]);
    const [scope, setScope] = useState('global');
    const [myRank, setMyRank] = useState(null);
    const [loading, setLoading] = useState(true);
    const { isAuthenticated } = useAuth();

    useEffect(() => {
        loadData();
    }, [scope]);

    const loadData = async () => {
        setLoading(true);
        try {
            const data = await analyticsAPI.getLeaderboard(scope);
            setLeaders(Array.isArray(data) ? data : []);
            if (isAuthenticated) {
                const rank = await analyticsAPI.getMyRank();
                setMyRank(rank);
            }
        } catch (err) {
            console.error(err);
        }
        setLoading(false);
    };

    const getRankEmoji = (rank) => {
        if (rank === 1) return '🥇';
        if (rank === 2) return '🥈';
        if (rank === 3) return '🥉';
        return `#${rank}`;
    };

    return (
        <div className="page">
            <div className="page-header">
                <div className="page-header-content">
                    <span className="section-badge">Compete</span>
                    <h1>Leader<span className="gradient-text">board</span></h1>
                    <p>See where you stand among thousands of developers. Keep learning, keep climbing.</p>
                </div>
            </div>

            <div className="container">
                {myRank && (
                    <div className="my-rank-card">
                        <div className="rank-big">#{myRank.rank}</div>
                        <div className="rank-details">
                            <h3>Your Rank</h3>
                            <p>{myRank.total_points} points · Top {myRank.percentile}% · {myRank.total_users} total users</p>
                        </div>
                    </div>
                )}

                <div className="tabs-bar">
                    {['global', 'weekly', 'monthly'].map((s) => (
                        <button key={s} onClick={() => setScope(s)} className={`tab-btn ${scope === s ? 'active' : ''}`}>
                            {s === 'global' ? '🌍' : s === 'weekly' ? '📅' : '📆'} {s.charAt(0).toUpperCase() + s.slice(1)}
                        </button>
                    ))}
                </div>

                {loading ? (
                    <div className="loading-list">
                        {[1, 2, 3, 4, 5].map((i) => <div key={i} className="skeleton-row"></div>)}
                    </div>
                ) : leaders.length > 0 ? (
                    <div className="leaderboard-list">
                        {leaders.map((entry, i) => (
                            <div key={i} className={`leaderboard-row ${i < 3 ? 'top-3' : ''}`}>
                                <div className="lb-rank">{getRankEmoji(entry.rank || i + 1)}</div>
                                <div className="lb-avatar">
                                    {entry.avatar ? (
                                        <img src={entry.avatar} alt="" />
                                    ) : (
                                        <div className="lb-avatar-placeholder">
                                            {entry.username?.[0]?.toUpperCase() || '?'}
                                        </div>
                                    )}
                                </div>
                                <div className="lb-info">
                                    <h4>{entry.username}</h4>
                                    {entry.streak_days > 0 && <span className="lb-streak">🔥 {entry.streak_days} day streak</span>}
                                </div>
                                <div className="lb-points">{entry.total_points} pts</div>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="empty-state">
                        <span className="empty-icon">🏆</span>
                        <h3>No leaderboard data yet</h3>
                        <p>Start practicing to appear on the leaderboard!</p>
                    </div>
                )}
            </div>
        </div>
    );
}
