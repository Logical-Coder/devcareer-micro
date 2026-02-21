import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { contentAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import './Pages.css';

export default function CourseDetail() {
    const { slug } = useParams();
    const { isAuthenticated } = useAuth();
    const [course, setCourse] = useState(null);
    const [loading, setLoading] = useState(true);
    const [enrolling, setEnrolling] = useState(false);
    const [enrolled, setEnrolled] = useState(false);

    useEffect(() => {
        loadCourse();
    }, [slug]);

    const loadCourse = async () => {
        setLoading(true);
        try {
            const data = await contentAPI.getCourse(slug);
            setCourse(data);
            setEnrolled(data.is_enrolled || false);
        } catch (err) {
            console.error(err);
        }
        setLoading(false);
    };

    const handleEnroll = async () => {
        setEnrolling(true);
        try {
            await contentAPI.enrollCourse(slug);
            setEnrolled(true);
        } catch (err) {
            console.error(err);
        }
        setEnrolling(false);
    };

    if (loading) {
        return (
            <div className="page">
                <div className="container" style={{ paddingTop: '6rem' }}>
                    <div className="skeleton-card" style={{ height: 300 }}></div>
                </div>
            </div>
        );
    }

    if (!course) {
        return (
            <div className="page">
                <div className="container" style={{ paddingTop: '6rem' }}>
                    <div className="empty-state">
                        <h3>Course not found</h3>
                        <Link to="/courses" className="btn btn-primary">Browse Courses</Link>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="page">
            <div className="detail-hero">
                <div className="container">
                    <Link to="/courses" className="back-link">← Back to Courses</Link>
                    <div className="detail-hero-content">
                        <div className="detail-info">
                            <div className="detail-badges">
                                <span className="badge badge-purple">{course.difficulty}</span>
                                {course.access_level === 'premium' && <span className="badge badge-gold">💎 Premium</span>}
                                <span className="badge badge-dim">⏱ {course.estimated_hours}h</span>
                            </div>
                            <h1>{course.title}</h1>
                            <p className="detail-desc">{course.description || course.short_description}</p>
                            <div className="detail-meta">
                                <span>by <strong>{course.author?.username || 'DevElevate'}</strong></span>
                                {course.enrollment_count > 0 && <span>👥 {course.enrollment_count} enrolled</span>}
                            </div>
                            <div className="detail-actions">
                                {isAuthenticated ? (
                                    enrolled ? (
                                        <button className="btn btn-outline" disabled>✅ Enrolled</button>
                                    ) : (
                                        <button onClick={handleEnroll} className="btn btn-primary btn-lg" disabled={enrolling}>
                                            {enrolling ? 'Enrolling...' : 'Enroll Now — Free'}
                                        </button>
                                    )
                                ) : (
                                    <Link to="/login" className="btn btn-primary btn-lg">Login to Enroll</Link>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div className="container">
                <div className="modules-section">
                    <h2>📖 Course Content</h2>
                    {course.modules?.map((module, mi) => (
                        <div key={module.id} className="module-card">
                            <div className="module-header">
                                <span className="module-number">{String(mi + 1).padStart(2, '0')}</span>
                                <h3>{module.title}</h3>
                                <span className="module-lesson-count">{module.lessons?.length || 0} lessons</span>
                            </div>
                            <div className="module-lessons">
                                {module.lessons?.map((lesson, li) => (
                                    <div key={lesson.id} className="lesson-item">
                                        <span className="lesson-type-icon">
                                            {lesson.content_type === 'video' ? '🎥' : lesson.content_type === 'exercise' ? '💻' : '📄'}
                                        </span>
                                        <span className="lesson-title">{lesson.title}</span>
                                        <span className="lesson-duration">{lesson.duration_minutes} min</span>
                                    </div>
                                ))}
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
