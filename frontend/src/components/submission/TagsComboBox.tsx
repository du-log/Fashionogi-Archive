import { useEffect, useRef, useState } from "react";
import { MISC_URL } from "../../utilities/MiscUtility";

type Tag = {
    id: number,
    name: string
}

interface ComboBoxProps {
    tags: string[],
    onSelect: (value: string) => void
}

function TagsComboBox ( {tags, onSelect} :  ComboBoxProps) {
    const [results, setResults] = useState([]);
    const [isOpen, setOpen] = useState<boolean>(false);
    const skipSearch = useRef<boolean>(false);
    const [value, setValue] = useState<string>('');
    const menuRef = useRef<HTMLUListElement | null>(null);

    useEffect(() => {
        if (skipSearch.current) {
            skipSearch.current = false;
            return;
        }

        const timerDebounce = setTimeout(async () => {
            if (value.length >= 0) {
                try {
                const res = await fetch(`${MISC_URL}/tags?q=${value}`);
                const data = await res.json();
                setResults(data);
                if(value.length > 0) {
                    setOpen(true);
                } else {
                    setOpen(false);
                }
                } catch (err) {
                    console.error("Search failed", err);
                }
            }
        }, 200);
        return () => clearTimeout(timerDebounce);
    }, [value, tags, isOpen]);

    useEffect(() => {
        const outsideClickHandle = (event: MouseEvent) => {
            if (!menuRef.current) return;
            const target = event.target;
            if (target instanceof Node && !menuRef.current.contains(target)) {
                skipSearch.current = true;
                setValue('');
                setOpen(false);
            }
        }
        document.addEventListener('mousedown', outsideClickHandle);
        return () => document.removeEventListener('mousedown', outsideClickHandle);
    }, []);

    return (
        <div className="relative w-full text-mabi-text">
            <input type="text" value={value} onChange={(e) => setValue(e.target.value)} placeholder="Search..." 
            className="w-full p-1 outline-1 outline-mabi-border-heavy bg-mabi-surface-muted" />
            
            {isOpen && results.length > 0 && (
                <ul className="absolute z-50 w-full outline-1 outline-mabi-border mt-1 max-h-60 overflow-y-auto bg-mabi-border" ref={menuRef}>
                    {results.map((item: Tag) => (
                        <li key={item.id} 
                        onClick={() => {
                            skipSearch.current = true;
                            onSelect(item.name);
                            setOpen(false);
                            setValue('');
                        }}
                        className="cursor-pointer bg-mabi-surface hover:bg-mabi-green p-2">
                            {item.name}
                        </li>
                    ))}
                </ul>
            )}
        </div>
    )
}

export default TagsComboBox;