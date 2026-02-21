/**
 * DevElevate API Service Layer
 * Centralized API calls with JWT token management.
 */

const API_BASE = 'http://localhost:8000/api/v1';

// ─── Token Management ────────────────────────────────────
function getTokens() {
    const tokens = localStorage.getItem('tokens');
    return tokens ? JSON.parse(tokens) : null;
}

function setTokens(tokens) {
    localStorage.setItem('tokens', JSON.stringify(tokens));
}

function clearTokens() {
    localStorage.removeItem('tokens');
    localStorage.removeItem('user');
}

function getUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

function setUser(user) {
    localStorage.setItem('user', JSON.stringify(user));
}

// ─── Base Fetch ──────────────────────────────────────────
async function apiFetch(endpoint, options = {}) {
    const tokens = getTokens();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers,
    };

    if (tokens?.access) {
        headers['Authorization'] = `Bearer ${tokens.access}`;
    }

    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers,
    });

    // Handle 401 - try refresh
    if (response.status === 401 && tokens?.refresh) {
        const refreshed = await refreshToken(tokens.refresh);
        if (refreshed) {
            headers['Authorization'] = `Bearer ${refreshed.access}`;
            return fetch(`${API_BASE}${endpoint}`, { ...options, headers });
        } else {
            clearTokens();
            window.location.href = '/login';
            return response;
        }
    }

    return response;
}

async function refreshToken(refresh) {
    try {
        const res = await fetch(`${API_BASE}/auth/refresh/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ refresh }),
        });
        if (res.ok) {
            const data = await res.json();
            setTokens(data);
            return data;
        }
        return null;
    } catch {
        return null;
    }
}

// ─── Auth API ────────────────────────────────────────────
export const authAPI = {
    async register(data) {
        const res = await fetch(`${API_BASE}/auth/register/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        const json = await res.json();
        if (res.ok) {
            setTokens(json.tokens);
            setUser(json.user);
        }
        return { ok: res.ok, data: json };
    },

    async login(email, password) {
        const res = await fetch(`${API_BASE}/auth/login/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password }),
        });
        const json = await res.json();
        if (res.ok) {
            setTokens(json.tokens);
            setUser(json.user);
        }
        return { ok: res.ok, data: json };
    },

    async logout() {
        const tokens = getTokens();
        if (tokens?.refresh) {
            await apiFetch('/auth/logout/', {
                method: 'POST',
                body: JSON.stringify({ refresh: tokens.refresh }),
            });
        }
        clearTokens();
    },

    getUser,
    getTokens,
    isAuthenticated() {
        return !!getTokens()?.access;
    },
};

// ─── Users API ───────────────────────────────────────────
export const usersAPI = {
    async getProfile() {
        const res = await apiFetch('/users/profile/');
        return res.json();
    },

    async updateProfile(data) {
        const res = await apiFetch('/users/profile/', {
            method: 'PUT',
            body: JSON.stringify(data),
        });
        return res.json();
    },

    async getDashboard() {
        const res = await apiFetch('/users/dashboard/');
        return res.json();
    },

    async getSkills() {
        const res = await apiFetch('/users/skills/');
        return res.json();
    },

    async addSkill(data) {
        const res = await apiFetch('/users/skills/', {
            method: 'POST',
            body: JSON.stringify(data),
        });
        return res.json();
    },

    async getActivity() {
        const res = await apiFetch('/users/activity/');
        return res.json();
    },
};

// ─── Content API ─────────────────────────────────────────
export const contentAPI = {
    async getCourses(params = '') {
        const res = await apiFetch(`/content/courses/${params ? '?' + params : ''}`);
        return res.json();
    },

    async getCourse(slug) {
        const res = await apiFetch(`/content/courses/${slug}/`);
        return res.json();
    },

    async enrollCourse(slug) {
        const res = await apiFetch(`/content/courses/${slug}/enroll/`, { method: 'POST' });
        return res.json();
    },

    async getMyCourses() {
        const res = await apiFetch('/content/courses/my_courses/');
        return res.json();
    },

    async completeLesson(lessonId) {
        const res = await apiFetch(`/content/lessons/${lessonId}/complete/`, { method: 'POST' });
        return res.json();
    },

    async getRoadmaps() {
        const res = await apiFetch('/content/roadmaps/');
        return res.json();
    },

    async getRoadmap(slug) {
        const res = await apiFetch(`/content/roadmaps/${slug}/`);
        return res.json();
    },

    async getCategories() {
        const res = await apiFetch('/content/categories/');
        return res.json();
    },

    async getTags() {
        const res = await apiFetch('/content/tags/');
        return res.json();
    },
};

// ─── Practice API ────────────────────────────────────────
export const practiceAPI = {
    async getQuestions(params = '') {
        const res = await apiFetch(`/practice/questions/${params ? '?' + params : ''}`);
        return res.json();
    },

    async getQuestion(slug) {
        const res = await apiFetch(`/practice/questions/${slug}/`);
        return res.json();
    },

    async submitAnswer(slug, data) {
        const res = await apiFetch(`/practice/questions/${slug}/submit/`, {
            method: 'POST',
            body: JSON.stringify(data),
        });
        return res.json();
    },

    async getTests() {
        const res = await apiFetch('/practice/tests/');
        return res.json();
    },

    async getTest(slug) {
        const res = await apiFetch(`/practice/tests/${slug}/`);
        return res.json();
    },

    async startTest(slug) {
        const res = await apiFetch(`/practice/tests/${slug}/start/`, { method: 'POST' });
        return res.json();
    },

    async getAttempts() {
        const res = await apiFetch('/practice/attempts/');
        return res.json();
    },
};

// ─── Interviews API ──────────────────────────────────────
export const interviewsAPI = {
    async getMentors() {
        const res = await apiFetch('/interviews/mentors/');
        return res.json();
    },

    async getSlots(mentorId) {
        const params = mentorId ? `?mentor=${mentorId}` : '';
        const res = await apiFetch(`/interviews/slots/${params}`);
        return res.json();
    },

    async bookInterview(data) {
        const res = await apiFetch('/interviews/book/', {
            method: 'POST',
            body: JSON.stringify(data),
        });
        return { ok: res.ok, data: await res.json() };
    },

    async getMyBookings() {
        const res = await apiFetch('/interviews/my-bookings/');
        return res.json();
    },
};

// ─── Payments API ────────────────────────────────────────
export const paymentsAPI = {
    async getPlans() {
        const res = await apiFetch('/payments/plans/');
        return res.json();
    },

    async subscribe(planId) {
        const res = await apiFetch('/payments/subscribe/', {
            method: 'POST',
            body: JSON.stringify({ plan_id: planId }),
        });
        return { ok: res.ok, data: await res.json() };
    },

    async getMySubscription() {
        const res = await apiFetch('/payments/my-subscription/');
        return { ok: res.ok, data: await res.json() };
    },

    async getTransactions() {
        const res = await apiFetch('/payments/transactions/');
        return res.json();
    },
};

// ─── Analytics API ───────────────────────────────────────
export const analyticsAPI = {
    async getLeaderboard(scope = 'global') {
        const res = await apiFetch(`/analytics/leaderboard/?scope=${scope}`);
        return res.json();
    },

    async getMyRank() {
        const res = await apiFetch('/analytics/my-rank/');
        return res.json();
    },

    async getStreak() {
        const res = await apiFetch('/analytics/streak/');
        return res.json();
    },

    async getPerformance(period = '') {
        const params = period ? `?period=${period}` : '';
        const res = await apiFetch(`/analytics/performance/${params}`);
        return res.json();
    },
};
