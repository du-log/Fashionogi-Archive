import { useEffect, useRef, useState } from "react";
import type { SlotKey } from "./SubmissionUpload";
import { MISC_URL } from "../../utilities/MiscUtility";

type Equipment = {
    id: number,
    name: string
}

interface ComboBoxProps {
    slot: SlotKey,
    value: string,
    onSelect: (slot: SlotKey, part: string, value: string) => void
}

function EquipmentComboBox ( {slot, value, onSelect} : ComboBoxProps ) {
    const [results, setResults] = useState([]);
    const [isOpen, setOpen] = useState<boolean>(false);
    const skipSearch = useRef<boolean>(false);
    const menuRef = useRef<HTMLUListElement | null>(null);

    useEffect(() => {
        if (skipSearch.current) {
            skipSearch.current = false;
            return;
        }

        const timerDebounce = setTimeout(async () => {
            if (value.length >= 3) {
                try {
                    let replace;
                    if (slot == 'accessory1' || slot =='accessory2') {
                        replace = 'accessory'
                    } else {
                        replace = slot;
                    }
                    
                    const res = await fetch(`${MISC_URL}/equipment?q=${value}&slot=${replace}`);
                    const data = await res.json();
                    setResults(data);
                    setOpen(true);
                } catch (err) {
                    console.error("Search failed", err);
                }
            } else {
                setOpen(false);
            }
        }, 200);
        return () => clearTimeout(timerDebounce);
    }, [value, slot])

    useEffect(() => {
        const outsideClickHandle = (event: MouseEvent) => {
            if (!menuRef.current) return;
            const target = event.target;
            if (target instanceof Node && !menuRef.current.contains(target)) {
                skipSearch.current = true;
                setOpen(false);
            }
        }
        document.addEventListener('mousedown', outsideClickHandle);
        return () => document.removeEventListener('mousedown', outsideClickHandle);
    }, []);

    return (
        <div className="relative w-full text-mabi-text">
            <input type="text" value={value} onChange={(e) => onSelect(slot, 'name', e.target.value)} placeholder="Item name..." 
            className="w-full p-1 outline-1 outline-mabi-border-heavy rounded bg-mabi-surface" />

            {isOpen && results.length > 0 && (
                <ul className="absolute z-10 w-full outline-1 outline-mabi-border mt-1 max-h-60 overflow-y-auto bg-mabi-border" ref={menuRef}>
                    {results.map((item: Equipment) => (
                        <li key={item.id} 
                        onClick={() => {
                            skipSearch.current = true;
                            onSelect(slot, 'name', item.name);
                            setOpen(false);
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

export default EquipmentComboBox;