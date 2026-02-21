import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { practiceAPI } from '../services/api';
import './Pages.css';

export default function Practice() {
    const [questions, setQuestions] = useState([]);
    const [tests, setTests] = useState([]);
    const [loading, setLoading] = useState(true);
    const [tab, setTab] = useState('questions');
    const [difficulty, setDifficulty] = useState('');

    useEffect(() => {
        loadData();
    }, [difficulty]);

    const loadData = async () => {
        setLoading(true);
        try {
            const params = difficulty ? `difficulty=${difficulty}` : '';
            const [qData, tData] = await Promise.all([
                practiceAPI.getQuestions(params),
                practiceAPI.getTests(),
            ]);
            setQuestions(qData.results || []);
            setTests(tData.results || []);
        } catch (err) {
            console.error(err);
        }
        setLoading(false);
    };

    const difficultyColor = (d) => {
        const colors = { easy: '#22c55e', medium: '#f59e0b', hard: '#ef4444' };
        return colors[d] || '#6366f1';
    };

    const typeIcon = (t) => {
        const icons = { mcq: '📝', coding: '💻', system_design: '🏗️', short_answer: '✍️' };
        return icons[t] || '📝';
    };

    return (
        <div className="page">
            <div className="page-header">
                <div className="page-header-content">
                    <span className="section-badge">Practice</span>
                    <h1>Sharpen Your <span className="gradient-text">Skills</span></h1>
                    <p>Solve curated problems from top tech companies. Track your progress and improve daily.</p>
                </div>
            </div>

            <div className="container">
                <div className="tabs-bar">
                    <button onClick={() => setTab('questions')} className={`tab-btn ${tab === 'questions' ? 'active' : ''}`}>
                        🧠 Questions ({questions.length})
                    </button>
                    <button onClick={() => setTab('tests')} className={`tab-btn ${tab === 'tests' ? 'active' : ''}`}>
                        ⏱ Tests ({tests.length})
                    </button>
                </div>

                {tab === 'questions' && (
                    <>
                        <div className="filter-bar">
                            {['', 'easy', 'medium', 'hard'].map((d) => (
                                <button key={d} onClick={() => setDifficulty(d)}
                                    className={`filter-chip ${difficulty === d ? 'active' : ''}`}>
                                    {d === '' ? '🎯 All' : d.charAt(0).toUpperCase() + d.slice(1)}
                                </button>
                            ))}
                        </div>

                        {loading ? (
                            <div className="loading-list">
                                {[1, 2, 3, 4].map((i) => <div key={i} className="skeleton-row"></div>)}
                            </div>
                        ) : (
                            <div className="question-list">
                                {questions.map((q, i) => (
                                    <div key={q.id} className="question-row">
                                        <div className="question-num">{String(i + 1).padStart(2, '0')}</div>
                                        <div className="question-icon">{typeIcon(q.question_type)}</div>
                                        <div className="question-info">
                                            <h4>{q.title}</h4>
                                            <div className="question-tags">
                                                {q.company_tags?.slice(0, 3).map((tag, ti) => (
                                                    <span key={ti} className="mini-tag">{tag}</span>
                                                ))}
                                            </div>
                                        </div>
                                        <div className="question-diff" style={{ color: difficultyColor(q.difficulty) }}>
                                            {q.difficulty}
                                        </div>
                                        <div className="question-points">🏆 {q.points}pts</div>
                                        <Link to={`/practice/${q.slug}`} className="btn btn-sm btn-outline">Solve</Link>
                                    </div>
                                ))}
                            </div>
                        )}
                    </>
                )}

                {tab === 'tests' && (
                    <div className="cards-grid">
                        {tests.map((test) => (
                            <div key={test.id} className="test-card">
                                <div className="test-card-header">
                                    <span className="test-type-badge">{test.test_type || 'practice'}</span>
                                </div>
                                <h3>{test.title}</h3>
                                <p>{test.description}</p>
                                <div className="test-meta">
                                    <span>⏱ {test.duration_minutes} min</span>
                                    <span>📝 {test.question_count || '?'} questions</span>
                                    <span>🎯 Pass: {test.passing_marks}%</span>
                                </div>
                                <Link to={`/tests/${test.slug}`} className="btn btn-primary btn-block" style={{ marginTop: '1rem' }}>
                                    Start Test
                                </Link>
                            </div>
                        ))}
                    </div>
                )}

                {!loading && tab === 'questions' && questions.length === 0 && (
                    <div className="empty-state">
                        <span className="empty-icon">🧠</span>
                        <h3>No questions found</h3>
                        <p>Try changing the difficulty filter.</p>
                    </div>
                )}
            </div>
        </div>
    );
}
