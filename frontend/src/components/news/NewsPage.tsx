import { useContext, useEffect, useState } from "react";
import { AuthContext } from "../../contexts/AuthContext";
import NewsCard from "./NewsCard";
import { NEWS_URL } from "../../utilities/MiscUtility";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkBreaks from "remark-breaks";
import remarkParse from "remark-parse";
import remarkRehype from "remark-rehype";
import { useToast } from "../../contexts/ToastContext";

export type Article = {
    id: number,
    title: string,
    description: string,
    type: string,
    context: string,
    created_at: string,
    author: string,
    views: number
}

function NewsPage() {
    const auth = useContext(AuthContext);
    const user = auth?.user ?? null;

    const [title, setTitle] = useState<string>('');
    const [description, setDescription] = useState<string>('');
    const [type, setType] = useState<string>('News');
    const [context, setContext] = useState<string>('');

    const [modalOpen, setModalOpen] = useState<boolean>(false);
    const [pageLoading, setLoading] = useState<boolean>(true);

    const [articles, setArticles] = useState<Article[]>([]);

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
                resetFields();
                setModalOpen(false);
                fetchArticles();
            }
        } catch (err) {
            console.log('Could not upload article', err);
        }
    }

    const fetchArticles = async () => {
        setLoading(true);

        const res = await fetch(`${NEWS_URL}`, {
            method: 'GET'
        });
        if (res.ok) {
            const data = await res.json();
            setArticles(data);
            setTimeout(() => {
                setLoading(false);
            }, 100);
        }
    }

    const resetFields = async () => {
        setTitle('');
        setDescription('');
        setType('News');
        setContext('');
    }

    useEffect(() => {
        document.documentElement.scrollTop = 0;
        const fetchArticles = async () => {
            const res = await fetch(`${NEWS_URL}`, {
                method: 'get'
            });
            if (res.ok) {
                const data = await res.json();
                setArticles(data);
                setTimeout(() => {
                    setLoading(false);
                }, 50);
            }
        }
        fetchArticles();
    }, [])

    return (
        <div className={`flex flex-col gap-5 min-h-[86vh] px-5 xl:px-[20%] py-20 text-mabi-text transition-opacity duration-200 ease-in-out ${pageLoading ? "opacity-0 pointer-events-none" : "opacity-100"}`}>
            <title>News and Announcements | Fashionogi Archive</title>
            <div className="relative flex items-center border-b border-mabi-border-heavy pb-2">
                <h1 className="text-4xl">Site News and Announcements</h1>
                {user && user.is_admin && (
                    <p className="absolute right-1 px-2 py-1 rounded outline hover:text-mabi-text-muted cursor-pointer" onClick={() => setModalOpen(true)}>Create New Post</p>
                )}
            </div>
            <div className="flex flex-col w-full p-5">
                <div className="grid grid-cols-3 xl:grid-cols-5 gap-5 w-full p-1 place-items-center">
                    {articles.map((item) => (
                        <div key={item.id} className="transition-transform duration-[0.2s] bg-mabi-surface hover:scale-101"><NewsCard news={item} /></div>
                    ))}
                </div>
            </div>
            {modalOpen && (
                <dialog className="modal modal-open mt-20">
                    <div className="modal-box flex flex-col gap-10 justify-center max-w-10/12 max-h-10/12 bg-mabi-surface-muted">
                        <div className="grid grid-cols-1 xl:grid-cols-2 gap-5 w-full h-full">
                            <div className="flex flex-col flex-1 gap-5 px-5">
                                <h1 className="text-4xl text-center">Write New Article</h1>
                                <div className="flex flex-col gap-2">
                                    <h1 className="text-2xl">Title</h1>
                                    <input className="w-full px-2 py-1 outline-1 outline-mabi-border-heavy bg-mabi-surface" type="text" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Title... (Required)" />
                                </div>
                                <div className="flex flex-col gap-2">
                                    <h1 className="text-2xl">Description</h1>
                                    <input className="w-full px-2 py-1 outline-1 outline-mabi-border-heavy bg-mabi-surface" type="text" value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Description... (Required)" />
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
                            <div className="flex flex-col flex-1 px-5 gap-5">
                                <h1 className="text-4xl text-center">Text Preview</h1>
                                <div className="max-w-none prose text-mabi-text bg-mabi-surface overflow-y-auto h-150">
                                    <Markdown remarkPlugins={[remarkGfm, remarkBreaks, remarkRehype, remarkParse]}>{context}</Markdown>
                                </div>
                            </div>
                        </div>
                        <div className="flex justify-center gap-2">
                            <button className="btn btn-success" onClick={newArticleHandler}>Submit</button>
                            <button className="btn btn-warning" onClick={() => {setModalOpen(false); resetFields()}}>Cancel</button>
                        </div>
                    </div>
                </dialog>
            )}
        </div>
    )
}

export default NewsPage;