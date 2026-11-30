import { createContext, useContext } from "react";

export type ToastType = 'success' | 'error' | 'info' | 'warning';
export type ToastPosition = 'top-right' | 'top-center' | 'bottom-left' | 'bottom-right';
type ToastAppearance = 'solid' | 'outline' | 'soft';

export interface ToastPreferences {
    position: ToastPosition,
    appearance: ToastAppearance,
    accentColor: string
}

export interface ToastItem {
    id: string,
    message: string,
    type: ToastType
}

type ToastContextType = {
    toasts: ToastItem[],
    preferences: ToastPreferences,
    showToast: (message: string, type?: ToastType, duration?: number) => void,
    dismissToast: (id: string) => void,
    updatePreferences: (newPreferences: Partial<ToastPreferences>) => void
}

export const ToastContext = createContext<ToastContextType | undefined>(undefined);

export function useToast() {
    const ctx = useContext(ToastContext);
    if (!ctx) throw new Error('useToast must be used within a ToastProvider');
    return ctx;
}