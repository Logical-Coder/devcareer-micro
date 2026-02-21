import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { contentAPI } from '../services/api';
import './Pages.css';

export default function Roadmaps() {
    const [roadmaps, setRoadmaps] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        contentAPI.getRoadmaps().then((data) => {
            setRoadmaps(data.results || []);
            setLoading(false);
        });
    }, []);

    return (
        <div className="page">
            <div className="page-header">
                <div className="page-header-content">
                    <span className="section-badge">Roadmaps</span>
                    <h1>Career <span className="gradient-text">Roadmaps</span></h1>
                    <p>Follow structured, week-by-week learning paths designed by industry experts.</p>
                </div>
            </div>

            <div className="container">
                {loading ? (
                    <div className="loading-grid">
                        {[1, 2].map((i) => <div key={i} className="skeleton-card"></div>)}
                    </div>
                ) : (
                    <div className="cards-grid cards-grid-2">
                        {roadmaps.map((rm) => (
                            <Link key={rm.id} to={`/roadmaps/${rm.slug}`} className="roadmap-card">
                                <div className="roadmap-header">
                                    <span className="roadmap-icon">🗺️</span>
                                    <div className="roadmap-meta-badges">
                                        <span className="badge badge-purple">{rm.difficulty}</span>
                                        <span className="badge badge-dim">📅 {rm.estimated_weeks} weeks</span>
                                    </div>
                                </div>
                                <h3>{rm.title}</h3>
                                <p>{rm.description}</p>
                                <div className="roadmap-footer">
                                    <span>{rm.step_count || 0} steps</span>
                                    <span className="course-arrow">Explore →</span>
                                </div>
                            </Link>
                        ))}
                    </div>
                )}

                {!loading && roadmaps.length === 0 && (
                    <div className="empty-state">
                        <span className="empty-icon">🗺️</span>
                        <h3>No roadmaps available yet</h3>
                        <p>Check back soon — new roadmaps are coming!</p>
                    </div>
                )}
            </div>
        </div>
    );
}
