import EquipDyeCard from "./EquipDyeCard";
import type { EquipmentDetail } from "./SubmissionPage";
import { Link } from "react-router-dom";

export default function EquipItemCard( {item} : {item: EquipmentDetail}) {

    return (
        <div className="relative flex flex-col gap-2 py-2 px-4 w-fit outline outline-mabi-border bg-mabi-green/50">
            <h5 className="text-xs text-mabi-text-muted">{item.slot}</h5>
            <Link to={'/gallery'} className="text-md hover:text-mabi-orange" title="Click to search for more styles using this item">{item.name}</Link>
            {!item.dyeable && (
                <h5 className="text-sm outline outline-mabi-border outline-offset-1 w-fit">Not Dyeable</h5>
            )}
            {item.dyeable && (
                <div className={`flex w-fit bg-mabi-surface-muted`}>
                    <EquipDyeCard item={item} />
                </div>
            )}
        </div>
    )
}