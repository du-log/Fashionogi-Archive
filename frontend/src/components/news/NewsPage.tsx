import { useContext, useEffect, useState } from "react";
import { AuthContext } from "../../contexts/AuthContext";
import NewsCard from "./NewsCard";
import { NEWS_URL } from "../../utilities/MiscUtility";
import { Link } from "react-router-dom";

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
    const [pageLoading, setLoading] = useState<boolean>(true);

    const [articles, setArticles] = useState<Article[]>([]);

    useEffect(() => {
        document.documentElement.scrollTop = 0;
        const fetchArticles = async () => {
            const res = await fetch(`${NEWS_URL}`, {
                method: 'get'
            });
            if (res.ok) {
                const data = await res.json();
                setArticles(data);
                setTimeout(() => setLoading(false), 50);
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
                    <Link to={'/news/create'} className="absolute right-1 px-2 py-1 rounded outline hover:text-mabi-text-muted cursor-pointer">Create New Post</Link>
                )}
            </div>
            <div className="flex flex-col w-full p-5">
                <div className="grid grid-cols-3 xl:grid-cols-4 gap-5 w-full p-1 place-items-center">
                    {articles.map((item) => (
                        <div key={item.id} className="transition-transform duration-[0.2s] bg-mabi-surface hover:scale-101 rounded-xl"><NewsCard news={item} /></div>
                    ))}
                </div>
            </div>
        </div>
    )
}

export default NewsPage;