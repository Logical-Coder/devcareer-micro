import { useState, useEffect } from 'react';
import { interviewsAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { Link } from 'react-router-dom';
import './Pages.css';

export default function Interviews() {
    const [mentors, setMentors] = useState([]);
    const [bookings, setBookings] = useState([]);
    const [loading, setLoading] = useState(true);
    const [tab, setTab] = useState('mentors');
    const { isAuthenticated } = useAuth();

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        setLoading(true);
        try {
            const mData = await interviewsAPI.getMentors();
            setMentors(mData.results || []);
            if (isAuthenticated) {
                const bData = await interviewsAPI.getMyBookings();
                setBookings(bData.results || bData || []);
            }
        } catch (err) {
            console.error(err);
        }
        setLoading(false);
    };

    return (
        <div className="page">
            <div className="page-header">
                <div className="page-header-content">
                    <span className="section-badge">Interviews</span>
                    <h1>Mock <span className="gradient-text">Interviews</span></h1>
                    <p>Book 1-on-1 sessions with experienced mentors from top tech companies.</p>
                </div>
            </div>

            <div className="container">
                <div className="tabs-bar">
                    <button onClick={() => setTab('mentors')} className={`tab-btn ${tab === 'mentors' ? 'active' : ''}`}>
                        👨‍🏫 Mentors
                    </button>
                    {isAuthenticated && (
                        <button onClick={() => setTab('bookings')} className={`tab-btn ${tab === 'bookings' ? 'active' : ''}`}>
                            📅 My Bookings ({bookings.length})
                        </button>
                    )}
                </div>

                {tab === 'mentors' && (
                    loading ? (
                        <div className="loading-grid">
                            {[1, 2, 3].map((i) => <div key={i} className="skeleton-card"></div>)}
                        </div>
                    ) : (
                        <div className="cards-grid">
                            {mentors.map((mentor) => (
                                <div key={mentor.id} className="mentor-card">
                                    <div className="mentor-avatar-lg">
                                        {mentor.user?.username?.[0]?.toUpperCase() || 'M'}
                                    </div>
                                    <h3>{mentor.user?.first_name} {mentor.user?.last_name}</h3>
                                    <p className="mentor-title">{mentor.title}</p>
                                    <p className="mentor-company">{mentor.company}</p>
                                    <div className="mentor-stats">
                                        <span>⭐ {mentor.rating || '4.8'}</span>
                                        <span>💼 {mentor.years_experience}+ yrs</span>
                                        <span>💰 ₹{mentor.hourly_rate}/hr</span>
                                    </div>
                                    <div className="mentor-specs">
                                        {mentor.specializations?.map((spec, i) => (
                                            <span key={i} className="spec-tag">{spec}</span>
                                        ))}
                                    </div>
                                    <p className="mentor-bio">{mentor.bio?.substring(0, 120)}...</p>
                                    {isAuthenticated ? (
                                        <button className="btn btn-primary btn-block">Book Session</button>
                                    ) : (
                                        <Link to="/login" className="btn btn-outline btn-block">Login to Book</Link>
                                    )}
                                </div>
                            ))}
                        </div>
                    )
                )}

                {tab === 'bookings' && (
                    bookings.length > 0 ? (
                        <div className="bookings-list">
                            {bookings.map((booking) => (
                                <div key={booking.id} className="booking-row">
                                    <div className="booking-date">
                                        <span className="booking-day">{booking.slot?.date}</span>
                                        <span className="booking-time">{booking.slot?.start_time} - {booking.slot?.end_time}</span>
                                    </div>
                                    <div className="booking-info">
                                        <h4>{booking.interview_type}</h4>
                                        <p>with {booking.slot?.mentor?.user?.username}</p>
                                    </div>
                                    <span className={`status-badge status-${booking.status}`}>{booking.status}</span>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="empty-state">
                            <span className="empty-icon">📅</span>
                            <h3>No bookings yet</h3>
                            <p>Browse mentors and book your first mock interview!</p>
                        </div>
                    )
                )}
            </div>
        </div>
    );
}
