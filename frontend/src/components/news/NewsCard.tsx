import { Link } from "react-router-dom";
import type { Article } from "./NewsPage";

function NewsCard( {news} : {news: Article} ) {

    return (
        <div className="w-70 h-50 outline-2 outline-mabi-border-heavy rounded-xl outline-offset-4 text-mabi-text" title={news.title}>
            <Link to={`/news/article/${news.id}`}>
                <div className="relative h-full w-full flex flex-col py-5 gap-2 h-full rounded-xl">
                    <h2 className="text-xl px-1 truncate w-65 px-2">{news.title}</h2>
                    <p className="bg-mabi-border-heavy py-1 px-2">{news.type}</p>
                    <p className="text-md px-2 w-65 text-wrap truncate">{news.description}</p>
                    <p className="absolute bottom-0 right-1 text-end text-sm text-mabi-text-muted">Read more...</p>
                </div>
            </Link>
        </div>
    )
}

export default NewsCard;