/* Provider file for Authentication Context */

import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import axios from 'axios';
import type { User } from "./AuthContext";
import { AuthContext } from "./AuthContext";

const BASE = import.meta.env.VITE_API_BASE_URL;
const api = axios.create({
        baseURL: BASE,
        withCredentials: true
    });

export default function AuthProvider( {children} : {children: ReactNode} ) {
    const [isAuth, setAuth] = useState<boolean>(false);
    const [user, setUser] = useState<User | null>(null);
    const [isLoading, setLoading] = useState<boolean>(true);
    const [softLoading, setSoftLoading] = useState<boolean>(false);

    const checkSession = async () => {
        if (!window.location.href.match("settings")) setLoading(true);
        try {
            const res = await api.get('/api/users/me');
            if (res) {
                setUser(res.data);
                setAuth(true);
            }
        } catch (err) {
            console.error('No session', err);
            setUser(null);
            setAuth(false);
        } finally {
            setLoading(false);
        }
    }

    const checkSessionSoft = async () => {
        setSoftLoading(true);
        try {
            const res = await api.get('/api/users/me');
            if (res) {
                setUser(res.data);
                setAuth(true);
            }
        } catch (err) {
            console.error('No session', err);
            setUser(null);
            setAuth(false);
        } finally {
            setSoftLoading(false);
        }
    }

    const login = async (email: string, password: string) => {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);

        try {
            const res = await api.post('/api/auth/login', formData);
            if (res) {
                setUser(res.data.user);
                setAuth(true);
                return true;
            }
        } catch (err) {
            console.error('Failed to login', err);
            return false;
        }
    }

    const logout = async () => {
        try {
            setLoading(true);
            await api.post('/api/auth/logout');
        } catch (err) {
            console.error('Request to logout failed', err);
        } finally {
            setAuth(false);
            setUser(null);
            window.location.reload();
        }
    }

    const register = async (username: string, email: string, password: string) => {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('email', email);
        formData.append('password', password);

        try {
            const res = await api.post('/api/auth/register', formData);
            if (res.data.success) {
                return true;
            } else {
                return {'success': res.data.success, 'message': res.data.message, 'type': res.data.type};
            }
        } catch (err) {
            console.error('Could not register account', err);
            return false;
        }
    }

    useEffect(() => {
        const initSession = async () => {
            try {
                const params = new URLSearchParams(window.location.search);
                const oauthToken = params.get('oauth_token');

                if (oauthToken) {
                    await api.post('/api/auth/oauth/session', {token: oauthToken});
                    window.history.replaceState({}, '', window.location.pathname);
                }

                const res = await api.get('/api/users/me');
                if (res) {
                    setUser(res.data);
                    setAuth(true);
                }
            } catch (err) {
                console.error('No session', err);
                setUser(null);
                setAuth(false);
            } finally {
                setLoading(false);
            }
        }
        initSession();
    }, [])

    return (
        <AuthContext.Provider value={{ isAuth, user, login, logout, register, isLoading, checkSession, checkSessionSoft, softLoading }}>
            {children}
        </AuthContext.Provider>
    )
}