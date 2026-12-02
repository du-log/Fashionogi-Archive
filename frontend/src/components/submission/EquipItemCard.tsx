import EquipDyeCard from "./EquipDyeCard";
import type { EquipmentDetail } from "./SubmissionPage";
import { Link } from "react-router-dom";

export default function EquipItemCard( {item} : {item: EquipmentDetail}) {

    return (
        <div className="relative flex flex-col gap-2 py-2 px-4 w-fit outline outline-mabi-border-heavy bg-mabi-green/50">
            <h5 className="text-xs text-mabi-text-muted">{item.slot}</h5>
            <Link to={'/gallery'} className="text-md hover:text-mabi-text-muted w-fit" title="Click to search for more styles using this item">{item.name}</Link>
            {!item.dyeable && (
                <h5 className="text-sm outline-1 outline-mabi-border-heavy bg-mabi-surface w-fit px-1 py-0.5">Not Dyeable</h5>
            )}
            {item.dyeable && (
                <div className={`flex`}>
                    <EquipDyeCard item={item} />
                </div>
            )}
        </div>
    )
}