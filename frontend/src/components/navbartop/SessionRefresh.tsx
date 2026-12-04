import { useContext } from "react";
import { AuthContext } from "../../contexts/AuthContext";
import { RefreshCwIcon } from "lucide-react";

export default function SessionRefresh() {
    const auth = useContext(AuthContext);
    const user = auth?.user ?? null;
    const checkSessionSoft = auth?.checkSessionSoft ?? (() => {});
    const softLoading = auth?.softLoading ?? true;

    return (
        <div className={`flex justify-center items-center text-mabi-text`}>
            <button className={`p-2 bg-mabi-surface hover:bg-mabi-surface-muted rounded-lg cursor-pointer 
            ${!user ? 'opacity-0 pointer-events-none cursor-default' : ''} 
            ${softLoading ? 'pointer-events-none cursor-default text-mabi-text-muted' : ''}`} onClick={() => checkSessionSoft()} disabled={softLoading} title="Refresh Session">
                {!softLoading ? <RefreshCwIcon size={20} /> : <span className="flex loading loading-spinner loading-xs w-5 items-center justify-center"></span>}
            </button>
        </div>
    )
}