import { useEffect, useRef, useState } from "react";
import { MISC_URL } from "../../utilities/MiscUtility";
import { useLocation } from "react-router-dom";

type Equipment = {
    id: number,
    name: string
}

interface ComboBoxProps {
    slot: string,
    value: string,
    setValue: (value: string) => void,
}

function EquipmentComboBox ( {slot, value, setValue} : ComboBoxProps ) {
    const [results, setResults] = useState([]);
    const [isOpen, setOpen] = useState<boolean>(false);
    const skipSearch = useRef<boolean>(false);
    const menuRef = useRef<HTMLUListElement | null>(null);
    const location = useLocation();

    useEffect(() => {
        if (skipSearch.current) {
            skipSearch.current = false;
            return;
        }

        const timerDebounce = setTimeout(async () => {
            if (value.length >= 3) {
                try {
                    const res = await fetch(`${MISC_URL}/equipment?q=${value}&slot=${slot}`);
                    const data = await res.json();
                    setResults(data);
                    const urlParam = new URLSearchParams(location.search);
                    const slotFromUrl = urlParam.get(`${slot}`)
                    if(value.length >= 3 && value !== slotFromUrl) {
                        setOpen(true);
                    } else {
                        setOpen(false);
                    }
                } catch (err) {
                    console.error("Search failed", err);
                }
            } else {
                setOpen(false);
            }
        }, 200);
        return () => clearTimeout(timerDebounce);
    }, [value, slot, location])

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
    }, [setValue]);

    return (
        <div className="relative w-30 text-mabi-text text-xs">
            <input type="text" value={value} onChange={(e) => setValue(e.target.value)} placeholder={`${slot}`} 
            className="w-full p-1 outline-1 outline-mabi-border-heavy rounded bg-mabi-surface" />

            {isOpen && results.length > 0 && (
                <ul className="absolute z-10 w-full outline-1 outline-mabi-border mt-1 max-h-60 overflow-y-auto bg-mabi-border" ref={menuRef}>
                    {results.map((item: Equipment) => (
                        <li key={item.id} 
                        onClick={() => {
                            skipSearch.current = true;
                            setValue(item.name);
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