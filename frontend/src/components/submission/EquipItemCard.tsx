import EquipDyeCard from "./EquipDyeCard";
import type { EquipmentDetail } from "./SubmissionPage";

export default function EquipItemCard( {item} : {item: EquipmentDetail}) {
    return (
        <div key={item.name} className="flex flex-col gap-2 py-2 px-4 outline outline-mabi-border bg-mabi-green/50">
            <h5 className="text-xs text-mabi-text-muted">{item.slot}</h5>
            <h4 className="text-md">{item.name}</h4>
            {!item.dyeable && (
                <h5 className="text-sm outline outline-mabi-border outline-offset-1 w-fit">Not Dyeable</h5>
            )}
            {item.dyeable && (
                <EquipDyeCard item={item} />
            )}
        </div>
    )
}