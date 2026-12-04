/* Authentication Context file, all endpoint connections utilized for user auth are in AuthProvider */

import { createContext } from "react";

export type User = {
    id: number,
    username: string,
    is_admin: boolean,
    avatar_id: string,
    title_name: string,
    title_type: string,
    auth_status: AuthStatus,
    email: string,
    notif_amt: number,
    pending_amt?: number
}

export interface AuthStatus {
    is_verified: boolean,
    has_password: boolean,
    has_recovery_code: boolean,
    discord_linked: boolean,
    discord_username?: string | null,
    discord_avatar?: string | null,
    google_linked: boolean,
    google_name?: string | null,
    google_email?: string | null,
    google_avatar?: string | null
}

type AuthContextType = {
    isAuth: boolean,
    user: User | null,
    login: (email: string, password: string) => Promise<boolean | undefined>,
    logout: () => Promise<void>,
    register: (username: string, email: string, password: string) => Promise<boolean | { success: boolean, message: string, type: string }>,
    isLoading: boolean,
    checkSession: () => Promise<void>,
    checkSessionSoft: () => Promise<void>,
    softLoading: boolean
}

export const AuthContext = createContext<AuthContextType | null>(null);