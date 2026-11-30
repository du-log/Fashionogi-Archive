import type { JSX } from "react";
import { useToast, type ToastPosition, type ToastType } from "../contexts/ToastContext";
import { AlertCircleIcon, AlertTriangleIcon, CheckIcon, InfoIcon, XIcon } from "lucide-react";

export default function ToastContainer () {
    const POSITIONS: Record<ToastPosition, string> = {
        'top-right': 'toast-top toast-end mt-16',
        'bottom-left': 'toast-bottom toast-start',
        'bottom-right': 'toast-bottom toast-end',
        'top-center': 'toast-top toast-center mt-16'
    }

    const ICONS: Record<ToastType, JSX.Element> = {
        success: <CheckIcon />,
        error: <AlertCircleIcon />,
        warning: <AlertTriangleIcon />,
        info: <InfoIcon />
    }

    const { toasts, preferences, dismissToast } = useToast();

    if (toasts.length === 0) return null;

    const cardStyle = (type: ToastType) => {
        if (preferences.appearance === 'outline') {
            return 'bg-mabi-surface-muted outline-2 outline-mabi-border-heavy text-mabi-text shadow-lg';
        }
        if (preferences.appearance === 'soft') {
            return 'bg-mabi-surface-muted/50 backdrop-blur outline-1 outline-mabi-border text-mabi-text shadow-md';
        }
        const alertMap: Record<ToastType, string> = {
            success: 'alert-success',
            error: 'alert-error',
            info: 'alert-info',
            warning: 'alert-warning'
        }
        // solid appearance
        return `${alertMap[type]} shadow-lg`;
    }

    return (
        <div className={`toast ${POSITIONS[preferences.position]} z-100 pointer-events-none`}>
            {toasts.map((toast) => (
                <div key={toast.id} className={`alert ${cardStyle(toast.type)} pointer-events-auto flex items-center justify-between gap-3 py-2 px-4 text-sm`}>
                    <div className="flex items-center gap-2">
                        {ICONS[toast.type]}
                        <p>{toast.message}</p>
                    </div>
                    <button type="button" onClick={() => dismissToast(toast.id)} className="btn btn-xs btn-circle btn-ghost">
                        <XIcon w-3 h-3 />
                    </button>
                </div>
            ))}
        </div>
    )
}