import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { MailIcon, KeyIcon } from "lucide-react";
import { AuthContext } from "../../contexts/AuthContext";
import { useContext, useEffect, useState } from "react";
import { AUTH_URL } from "../../utilities/MiscUtility";

const noopCheckSession = async (): Promise<void> => {};

function LoginPage() {
    const auth = useContext(AuthContext);
    const login = auth?.login ?? (() => {});
    const checkSession = auth?.checkSession ?? noopCheckSession;
    const [email, setEmail] = useState<string>('');
    const [password, setPassword] = useState<string>('');
    const [loginMsg, setLoginMsg] = useState<string>('');
    const [isSuccess, setSuccess] = useState<boolean>(false);
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();
    const oauthError = searchParams.get("error");

    const handleLogin = async (e: React.SubmitEvent) => {
        setLoginMsg('');
        e.preventDefault();
        if (!email || !password) return setLoginMsg('Missing email or password.');
        try {
            setLoginMsg('Authenticating...');
            const res = await login(email, password);
            if (res) {
                setSuccess(true);
                setLoginMsg('Success! Redirecting...');
                checkSession();
            } else {
                setLoginMsg('Invalid email or password.');
            }
        } catch (err) {
            console.log('Could not login', err);
        }
    }

    useEffect(() => {
        if (auth?.isAuth) {
            setTimeout(() => {navigate('/')}, 1000);
        }
    }, [auth?.isAuth, navigate, checkSession])

    return (
        <div className="flex flex-col gap-4 items-center justify-center w-full h-[100vh] text-mabi-text bg-mabi-surface-muted">
            <title>Log In | Fashionogi Archive</title>
            <div className="flex flex-col items-center py-5 px-10 outline-1 rounded-xl bg-[#00660070]">
                <h1 className="text-4xl text-[#ffffff] italic">Fashionogi Archive</h1>
                <h5 className="text-lg text-[#ffd700] italic">Discover your Erinn Style</h5>
            </div>
            <div className="relative flex flex-col items-center px-20 py-10 outline outline-mabi-border bg-mabi-surface gap-5">
                <h1 className="text-4xl text-mabi-text-muted font-bold py-10">Sign In</h1>
                <form method="POST" onSubmit={(e) => handleLogin(e)} className="flex flex-col gap-5 text-md w-full">
                    <div className="flex gap-2 items-center w-full justify-between">
                        <label><MailIcon size={25}/></label>
                        <input type="email" className="bg-mabi-surface-muted p-1 w-60" autoComplete="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
                    </div>
                    <div className="flex flex-col gap-1 items-end w-full">
                        <div className="flex gap-2 items-center w-full justify-between">
                            <label><KeyIcon size={25} /></label>
                            <input type="password" className="bg-mabi-surface-muted p-1 w-60" autoComplete="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
                        </div>
                    </div>
                    <a href="/recover" target="_blank" className="text-xs text-center text-mabi-text-muted hover:underline">Forgot password? Use a recovery code</a>
                    <span className={`text-sm ${isSuccess ? 'text-[#00aa00]' : 'text-[#aa0000]'}`}>{loginMsg}</span>
                    <button type="submit" className="rounded-lg bg-[#006000] px-2 py-3 cursor-pointer transition-color duration-50 hover:bg-[#008000] font-bold text-[#eeeeee] outline outline-[#ffffff90]">Log In</button>
                </form>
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
                <div className="flex flex-col items-center">Don't have an account?<Link to='/register'><p className="text-md text-mabi-text-muted hover:text-mabi-gold">Register here!</p></Link></div>
                <Link to={'/'} className="w-fit"><p className="place-self-center text-sm rounded px-2 py-1 outline hover:text-mabi-gold">Return to Home</p></Link>
            </div>
        </div>
    )
}

export default LoginPage;