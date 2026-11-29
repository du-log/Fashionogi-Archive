import { useState, type SubmitEventHandler } from "react"
import { AUTH_URL } from "../../utilities/MiscUtility";
import { CheckIcon, EyeIcon, EyeOffIcon, XIcon } from "lucide-react";

const getPasswordStrength = (pw: string) => {
    if (!pw) return { label: "", color: "bg-transparent", textColor: "", width: "w-0" };
    
    let score = 0;

    if (pw.length >= 8) score += 1;

    if (pw.length >= 12) score += 1;

    if (/[A-Z]/.test(pw)) score += 1;

    if (/[a-z]/.test(pw)) score += 1;

    if (/[0-9]/.test(pw)) score += 1;

    if (/[^A-Za-z0-9]/.test(pw)) score += 1;

    if (score < 3) return { label: "Weak", color: "bg-[#ff0000]", textColor: "text-[#ff0000]", width: "w-1/3" };
    if (score < 5) return { label: "Medium", color: "bg-[#eab308]", textColor: "text-[#eab308]", width: "w-2/3" };

    return { label: "Strong", color: "bg-[#00fa70]", textColor: "text-[#00fa70]", width: "w-full" };
}

export default function PasswordRecovery() {
    const [email, setEmail] = useState<string>('');
    const [recoveryCode, setRecoveryCode] = useState<string>('');
    const [password, setPassword] = useState<string>('');
    const [verifyPw, setVerifyPw] = useState<string>('');
    const [pwErr, setPwErr] = useState<string>('');

    const [showPw, setShowPw] = useState<boolean>(false);
    const strength = getPasswordStrength(password);

    const [verified, setVerified] = useState<boolean>(false);
    const [onPwForm, setOnForm] = useState<boolean>(false);
    const [emailCheck, setEmailCheck] = useState<boolean>(false);
    const [loading, setLoading] = useState<boolean>(false);

    const [msg, setMsg] = useState<string>('');

    const requirements = [
        {label: '8-16 characters', met: password.length >= 8 && password.length <= 16},
        {label: 'One uppercase letter', met: /[A-Z]/.test(password)},
        {label: 'One lowercase letter', met: /[a-z]/.test(password)},
        {label: 'One number', met: /[0-9]/.test(password)},
        {label: 'One special character', met: /[^A-Za-z0-9]/.test(password)},
        {label: 'No spaces', met: password.length > 0 && !/\s/.test(password)}
    ]

    const verifyUser: SubmitEventHandler<HTMLFormElement> = async (e) => {
        e.preventDefault();
        if (!email || !recoveryCode) {
            setMsg('Email and/or recovery code fields cannot be empty.');
            return;
        }
        setMsg('');
        setEmailCheck(true);
        try {
            const res = await fetch(`${AUTH_URL}/recovery/verify`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    'email': email,
                    'recovery_code': recoveryCode
                })
            })
            if (res.ok) {
                setOnForm(true);
            } else {
                setMsg('Invalid email and/or recovery code.');
            }
        } catch (err) {
            console.error('Could not verify email', err);
            setMsg('Could not verify email and/or code.');
        } finally {
            setEmailCheck(false);
        }
    }

    const recoverPw = async () => {
        if (password.length === 0 ) {
            setPwErr('Field required.');
            return;
        }
        if (password.length > 0 && password.length < 8) {
            setPwErr('Password must be between 8 and 16 characters, no spaces.');
            return;
        }
        if (/\s/.test(password)) {
            setPwErr('Password cannot contain spaces.');
            return;
        }
        if (!/[A-Z]/.test(password) || !/[a-z]/.test(password) || !/[0-9]/.test(password) || !/[^A-Za-z0-9]/.test(password)) {
            setPwErr('Password does not fulfill requirements.')
            return;
        }
        if (verifyPw !== password) {
            setPwErr('Passwords do not match.')
            return;
        }

        setPwErr('');
        setLoading(true);
        try {
            const res = await fetch(`${AUTH_URL}/recovery/change-password`, {
                headers: {'Content-Type': 'application/json'},
                method: 'PATCH',
                body: JSON.stringify({
                    'email': email,
                    'new_pw': password
                })
            })
            if (res.ok) {
                setVerified(true);
            }
        } catch (err) {
            console.error('Could not recover password', err);
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="flex flex-col items-center justify-center w-full h-[100vh] text-mabi-text bg-mabi-surface-muted">
            {!onPwForm && (
                <div className="relative flex flex-col items-center px-20 py-10 outline-1 outline-mabi-border-heavy bg-mabi-surface gap-10">
                    <h1 className="text-3xl">Verify Email</h1>
                    <form onSubmit={verifyUser} className="flex flex-col items-center gap-5 text-md w-95">
                        <div className="flex items-center justify-between gap-5 w-full p-1">
                            <p>Email</p>
                            <input type="email" placeholder="Ex: Email@email.com" value={email} onChange={(e) => setEmail(e.target.value)} className="p-1 bg-mabi-surface-muted" />
                        </div>
                        <div className="flex items-center justify-between gap-5 w-full p-1">
                            <p>Recovery Code</p>
                            <input type="text" placeholder="MABI-XXXX-XXXX-XXXX" value={recoveryCode} onChange={(e) => setRecoveryCode(e.target.value)} className="p-1 uppercase bg-mabi-surface-muted" />
                        </div>
                        <span className="text-[#C00000] text-wrap w-full">{msg}</span>
                        <button type="submit" className="btn" disabled={emailCheck}>{!emailCheck ? 'Verify' : 'Verifying...'}</button>
                    </form>
                </div>
            )}
            {onPwForm && !verified && (
                <div className="flex flex-col gap-5 p-10 outline-1 outline-mabi-border-heavy w-fit bg-mabi-surface">
                    <p className="text-3xl text-center">New Password</p>
                    <div className="flex flex-col gap-5">
                        <div className="flex flex-col gap-5">
                            <div className="flex gap-5 w-full items-center justify-between">
                                <label htmlFor="passwordL">New Password</label>
                                <div className="relative flex items-center w-fit">
                                    <input className={`bg-mabi-surface-muted px-2 py-1 ${pwErr.length > 0 ? 'outline-2 outline-[#FF0000]' : ''}`} type={showPw ? 'text' : 'password'} pattern="^(?=.*[0-9])(?=.*[a-z])(?=.*[A-Z])(?=.*\W)(?!.* ).{8.16}$" id="passwordL" value={password} onChange={(e) => setPassword(e.target.value)} required
                                    title="Must contain at least one number, one uppercase letter, one lowercase letter, one special character, no spaces, and be between 8-16 characters" maxLength={16} />
                                    <p className={`absolute right-1 z-100 cursor-pointer text-sm ${showPw ? 'text-mabi-text/25' : ''}`} onClick={() => setShowPw((show) => !show)}>{showPw ? <EyeOffIcon size={20} /> : <EyeIcon size={20} />}</p>
                                </div>
                            </div>
                            {password.length > 0 && (
                                <>
                                <div className="flex flex-col w-fit place-self-end bg-mabi-surface-muted outline-1 outline-mabi-border-heavy p-2">
                                    <div className="w-full h-1.5 bg-[#00000090] rounded-full overflow-hidden">
                                        <div className={`h-full transition-all duration-300 ${strength.width} ${strength.color}`} />
                                    </div>
                                    <p className={`${strength.textColor} text-end`}>{strength.label}</p>
                                    <div className="p-1 flex flex-col text-sm items-end">
                                        {requirements.map((req) => (
                                            <div className="flex gap-1 items-center">
                                                <p className={`${req.met ? 'text-[#00B00090]' : 'text-[#A00000]'}`}>{req.label}</p>
                                                <p className={`${req.met ? 'text-[#00B00090]' : 'text-[#A00000]'}`}>{req.met ? <CheckIcon /> : <XIcon />}</p>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                                </>
                            )}
                            <div className="flex gap-5 w-full items-center justify-between">
                                <label htmlFor="verifyL">Confirm Password</label>
                                <input className={`bg-mabi-surface-muted px-2 py-1 ${pwErr.length > 0 ? 'outline-2 outline-[#ff0000]' : ''}`} type='password' id="verifyL" value={verifyPw} onChange={(e) => setVerifyPw(e.target.value)} required />
                            </div>
                        </div>
                        <div className="text-[#ff0000] flex flex-wrap w-60">{pwErr}</div>
                        <div className="flex justify-center items-center">
                            <button className="btn btn-success w-fit" onClick={recoverPw} disabled={loading}>{!loading ? 'Change Password' : 'Processing...'}</button>
                        </div>
                    </div>
                </div>
            )}
            {verified && (
                <div className="flex flex-col bg-mabi-surface p-5 outline-1 outline-mabi-border-heavy gap-5 text-center text-lg max-w-7/12">
                    <p className="text-4xl">Success!</p>
                    <p>Your password has been changed. You may now log in.</p>
                    <p>After logging in, we strongly recommend going immediately to the Settings and generating a new recovery code.</p>
                    <p>You may now close this window.</p>
                </div>
            )}
        </div>
    )
}