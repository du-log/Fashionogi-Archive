import { useSearchParams } from "react-router-dom";

export function LoginOAuthAndRecovery({ AUTH_URL }: { AUTH_URL: string }) {
    const [searchParams] = useSearchParams();
    const oauthError = searchParams.get("error");

    return (
        <div className="flex flex-col gap-3 w-full">
            {oauthError && (
                <div className="p-2 text-xs bg-error/20 border border-error text-error">
                    OAuth sign-in could not be completed ({oauthError}).
                </div>
            )}
            <div className="flex items-center gap-2 my-1">
                <hr className="flex-1 border-mabi-border" />
                <span className="text-xs text-mabi-text-muted">OR</span>
                <hr className="flex-1 border-mabi-border" />
            </div>
            <div className="flex flex-col gap-2">
                <a href={`${AUTH_URL}/discord/login`} className="btn btn-sm w-full bg-[#5865F2] hover:bg-[#4752C4] text-white border-none">
                    Continue with Discord
                </a>
                <a href={`${AUTH_URL}/google/login`} className="btn btn-sm w-full bg-white hover:bg-gray-200 text-black border border-mabi-border">
                    Continue with Google
                </a>
            </div>
        </div>
    );
}