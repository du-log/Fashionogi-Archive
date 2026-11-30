import { useCallback, useState, type ReactNode } from "react";
import type { ToastItem, ToastPreferences, ToastType } from "./ToastContext";
import { ToastContext } from "./ToastContext";

const DEFAULT_PREFS: ToastPreferences = {
    position: 'bottom-right',
    appearance: 'solid',
    accentColor: 'theme'
}

const STORAGE_KEY = 'fashionogi_toast_prefs';

export function ToastProvider( { children } : { children: ReactNode } ) {
    const [toasts, setToasts] = useState<ToastItem[]>([]);
    const [preferences, setPreferences] = useState<ToastPreferences>(() => {
        try {
            const saved = localStorage.getItem(STORAGE_KEY);
            return saved ? { ...DEFAULT_PREFS, ...JSON.parse(saved) } : DEFAULT_PREFS;
        } catch {
            return DEFAULT_PREFS;
        }
    });

    const dismissToast = useCallback((id: string) => {
        setToasts((prev) => prev.filter((t) => t.id !== id));
    }, []);

    const showToast = useCallback((message: string, type: ToastType = 'info', duration = 3500) => {
        const id = crypto.randomUUID();
        setToasts((prev) => [...prev, {id, message, type}])
        if (duration > 0) {
            setTimeout(() => dismissToast(id), duration);
        }
    }, [dismissToast]);

    const updatePreferences = useCallback((newPrefs: Partial<ToastPreferences>) => {
        setPreferences((prev) => {
            const updated = { ...prev, ...newPrefs };
            localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
            return updated;
        })
    }, []);

    return (
        <ToastContext.Provider value={ {toasts, preferences, showToast, dismissToast, updatePreferences} }>
            {children}
        </ToastContext.Provider>
    )
}