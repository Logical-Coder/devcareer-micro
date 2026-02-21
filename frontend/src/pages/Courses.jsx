import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { contentAPI } from '../services/api';
import './Pages.css';

export default function Courses() {
    const [courses, setCourses] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('all');

    useEffect(() => {
        loadCourses();
    }, [filter]);

    const loadCourses = async () => {
        setLoading(true);
        try {
            const params = filter !== 'all' ? `difficulty=${filter}` : '';
            const data = await contentAPI.getCourses(params);
            setCourses(data.results || []);
        } catch (err) {
            console.error(err);
        }
        setLoading(false);
    };

    const difficultyColor = (d) => {
        const colors = { beginner: '#22c55e', intermediate: '#f59e0b', advanced: '#ef4444' };
        return colors[d] || '#6366f1';
    };

    return (
        <div className="page">
            <div className="page-header">
                <div className="page-header-content">
                    <span className="section-badge">Learn</span>
                    <h1>Courses & <span className="gradient-text">Programs</span></h1>
                    <p>Structured learning paths crafted by industry experts to help you master every skill.</p>
                </div>
            </div>

            <div className="container">
                <div className="filter-bar">
                    {['all', 'beginner', 'intermediate', 'advanced'].map((f) => (
                        <button key={f} onClick={() => setFilter(f)} className={`filter-chip ${filter === f ? 'active' : ''}`}>
                            {f === 'all' ? '🎯 All' : f.charAt(0).toUpperCase() + f.slice(1)}
                        </button>
                    ))}
                </div>

                {loading ? (
                    <div className="loading-grid">
                        {[1, 2, 3].map((i) => <div key={i} className="skeleton-card"></div>)}
                    </div>
                ) : (
                    <div className="cards-grid">
                        {courses.map((course) => (
                            <Link to={`/courses/${course.slug}`} key={course.id} className="course-card">
                                <div className="course-card-top">
                                    <div className="course-badge" style={{ background: `${difficultyColor(course.difficulty)}20`, color: difficultyColor(course.difficulty) }}>
                                        {course.difficulty}
                                    </div>
                                    {course.access_level === 'premium' && <span className="premium-badge">💎 Premium</span>}
                                </div>
                                <h3 className="course-title">{course.title}</h3>
                                <p className="course-desc">{course.short_description}</p>
                                <div className="course-meta">
                                    <span>⏱ {course.estimated_hours}h</span>
                                    <span>📖 {course.module_count || 0} modules</span>
                                    {course.average_rating > 0 && <span>⭐ {course.average_rating}</span>}
                                </div>
                                <div className="course-footer">
                                    <span className="course-author">by {course.author?.username || 'DevElevate'}</span>
                                    <span className="course-arrow">→</span>
                                </div>
                            </Link>
                        ))}
                    </div>
                )}

                {!loading && courses.length === 0 && (
                    <div className="empty-state">
                        <span className="empty-icon">📚</span>
                        <h3>No courses found</h3>
                        <p>Try a different filter or check back later.</p>
                    </div>
                )}
            </div>
        </div>
    );
}
