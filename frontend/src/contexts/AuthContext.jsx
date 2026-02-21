import { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
    const [user, setUser] = useState(authAPI.getUser());
    const [loading, setLoading] = useState(false);

    const login = async (email, password) => {
        setLoading(true);
        const result = await authAPI.login(email, password);
        if (result.ok) {
            setUser(result.data.user);
        }
        setLoading(false);
        return result;
    };

    const register = async (data) => {
        setLoading(true);
        const result = await authAPI.register(data);
        if (result.ok) {
            setUser(result.data.user);
        }
        setLoading(false);
        return result;
    };

    const logout = async () => {
        await authAPI.logout();
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, login, register, logout, loading, isAuthenticated: !!user }}>
            {children}
        </AuthContext.Provider>
    );
}

export const useAuth = () => useContext(AuthContext);
