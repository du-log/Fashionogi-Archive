import { useState } from "react";
import EquipDyeCard from "./EquipDyeCard";
import type { EquipmentDetail } from "./SubmissionPage";
import { Link } from "react-router-dom";

function slotLink(slot: string, item_name: string): string {
    if (slot === 'headgear') {
        return `/gallery?headgear=${item_name}`;
    } else if (slot === 'body') {
        return `/gallery?body=${item_name}`;
    } else if (slot === 'gloves') {
        return `/gallery?gloves=${item_name}`;
    } else if (slot === 'shoes') {
        return `/gallery?shoes=${item_name}`;
    } else if (slot === 'back') {
        return `/gallery?back=${item_name}`;
    } else if (slot === 'tail') {
        return `/gallery?tail=${item_name}`;
    } else if (slot === 'face') {
        return `/gallery?face=${item_name}`;
    } else {
        return `/gallery?access=${item_name}`
    }
}

export default function EquipItemCard( {item} : {item: EquipmentDetail}) {
    const [hovered, setHovered] = useState<boolean>(false);

    return (
        <div className={`flex flex-col gap-2 py-2 px-4 w-fit outline-1 outline-mabi-border-heavy bg-mabi-green/50`}>
            <h5 className="text-xs text-mabi-text-muted">{item.slot}</h5>
            <Link to={slotLink(item.slot, item.name)} className="text-md hover:text-mabi-text-muted w-fit" title="Click to search for more styles using this item">{item.name}</Link>
            {!item.dyeable && (
                <h5 className="text-sm outline-1 outline-mabi-border-heavy bg-mabi-surface w-fit px-1 py-0.5">Not Dyeable</h5>
            )}
            <p className={`text-xs text-mabi-text-muted w-fit hover:text-mabi-text ${item.dyeable ? 'cursor-pointer' : 'hidden'}`} onClick={() => {if(item.dyeable) {setHovered((prev) => !prev)}}}>{hovered ? 'Hide Parts' : 'Show Parts'}</p>
            {item.dyeable && hovered && (
                <EquipDyeCard item={item} />
            )}
        </div>
    )
}