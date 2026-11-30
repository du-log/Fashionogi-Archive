import { useContext, useEffect, useState } from "react";
import { AuthContext } from "../../contexts/AuthContext";
import { useToast } from "../../contexts/ToastContext";
import { NEWS_URL } from "../../utilities/MiscUtility";
import { useNavigate } from "react-router-dom";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkBreaks from "remark-breaks";
import remarkRehype from "remark-rehype";
import remarkParse from "remark-parse";

export default function ArticleCreate() {
    const auth = useContext(AuthContext);
    const user = auth?.user ?? null;
    const userLoading = auth?.isLoading ?? true;
    const navigate = useNavigate();

    const [title, setTitle] = useState<string>('');
    const [description, setDesc] = useState<string>('');
    const [context, setContext] = useState<string>('');
    const [type, setType] = useState<string>('News');
    const [isLoading, setLoading] = useState<boolean>(true);

    const { showToast } = useToast();

    const newArticleHandler = async () => {
        const formData = new FormData();
        if (title.length === 0 || description.length === 0 || context.length === 0) {
            showToast('Fields cannot be empty.', 'error');
            return;
        }

        try {
            formData.append('title', title);
            formData.append('description', description);
            formData.append('type', type);
            formData.append('context', context);

            const res = await fetch (`${NEWS_URL}`, {
                method: 'POST',
                body: formData,
                credentials: 'include'
            });

            if (res.ok) {
                showToast('New article successfully created!');
                navigate('/news');
            }
        } catch (err) {
            console.log('Could not upload article', err);
        }
    }

    useEffect(() => {
        document.documentElement.scrollTop = 0;
        const adminCheck = () => {
            if (!userLoading && (!user || !user.is_admin)) navigate('/');
            setTimeout(() => setLoading(false), 50);
        }
        adminCheck();
    }, [user, navigate, userLoading])

    return (
        <div className={`flex flex-col gap-10 justify-center w-full min-h-[69vh] px-5 xl:px-[20%] text-mabi-text transition-fade-in-out duration-200 ${isLoading ? 'opacity-0 pointer-events-none' : 'opacity-100'}`}>
            <div className="grid grid-cols-2 gap-5 w-full h-full">
                <div className="flex flex-col flex-1 gap-5 p-5 outline-1 outline-mabi-border-heavy bg-mabi-surface-muted">
                    <h1 className="text-4xl text-center">Write New Article</h1>
                    <div className="flex flex-col gap-2">
                        <h1 className="text-2xl">Title</h1>
                        <input className="w-full px-2 py-1 outline-1 outline-mabi-border-heavy bg-mabi-surface" type="text" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Title... (Required)" />
                    </div>
                    <div className="flex flex-col gap-2">
                        <h1 className="text-2xl">Description</h1>
                        <input className="w-full px-2 py-1 outline-1 outline-mabi-border-heavy bg-mabi-surface" type="text" value={description} onChange={(e) => setDesc(e.target.value)} placeholder="Description... (Required)" />
                    </div>
                    <div>
                        <h1 className="text-2xl">Article Type</h1>
                        <select id="gender" value={type} onChange={(e) => setType(e.target.value)} 
                        className="bg-mabi-surface p-1">
                            <option value="News">Site News</option>
                            <option value="Maintenance">Maintenance</option>
                            <option value="Update">Site Update</option>
                            <option value="Announcement">Announcement</option>
                        </select>
                    </div>
                    <div className="flex flex-col gap-2">
                        <h1 className="text-2xl">Context</h1>
                        <textarea className="w-full px-2 py-1 resize-none outline-1 outline-mabi-border-heavy bg-mabi-surface" rows={10} value={context} onChange={(e) => setContext(e.target.value)} placeholder="Context..." />
                    </div>
                </div>
                <div className="flex flex-col flex-1 p-5 gap-5 outline-1 outline-mabi-border-heavy bg-mabi-surface-muted">
                    <h1 className="text-4xl text-center">Text Preview</h1>
                    <div className="max-w-none prose text-mabi-text bg-mabi-surface overflow-y-auto h-150">
                        <Markdown remarkPlugins={[remarkGfm, remarkBreaks, remarkRehype, remarkParse]}>{context}</Markdown>
                    </div>
                </div>
            </div>
            <div className="flex justify-center gap-2">
                <button className="btn btn-success" onClick={newArticleHandler}>Submit</button>
                <button className="btn btn-warning" onClick={() => navigate('/news')}>Cancel</button>
            </div>
        </div>
    )
}