import type { EquipmentDetail } from "./SubmissionPage";

function DyeBox(hex_part: string, rgb_part: string, part: string) {
    return (
        <div className="relative flex flex-col outline-1 outline-mabi-border-heavy bg-mabi-surface-muted items-center w-35 gap-0.5 py-0.5">
            <p className="text-xs absolute top-0 left-1 text-mabi-text-muted">{part}</p>
            <div className="flex gap-1 items-center justify-center">
                <p className="text-sm">{hex_part.toUpperCase()}</p>
                <div className="w-4 h-4 rounded-full outline-1 outline-mabi-border-heavy" style={{backgroundColor: hex_part}} />
            </div>
            <div className="border-y-1 w-full border-mabi-border" />
            <p className="text-sm text-center">RGB: {rgb_part}</p>
        </div>
    )
}

export default function EquipDyeCard( {item} : {item: EquipmentDetail}) {
    return (
        <div className="flex flex-col text-mabi-text gap-2 w-fit h-fit">
            <div className={`grid grid-cols-1 gap-2 place-items-center ${((item.partA && item.partB) || (item.partB && item.partC) || (item.partA && item.partC)) && 'grid-cols-2'} ${(item.partA && item.partB && item.partC) && 'grid-cols-3'}`}>
                {item.partA && item.partA_RGB && (
                    DyeBox(item.partA, item.partA_RGB, 'A')
                )}
                {item.partB && item.partB_RGB && (
                    DyeBox(item.partB, item.partB_RGB, 'B')
                )}
                {item.partC && item.partC_RGB && (
                    DyeBox(item.partC, item.partC_RGB, 'C')
                )}
            </div>
            {(item.partD || item.partE || item.partF) && (
                <div className={`grid grid-cols-1 gap-2 place-items-center ${(item.partD && item.partE) || (item.partE && item.partF) || (item.partD && item.partF) && 'grid-cols-2'} ${(item.partD && item.partE && item.partF) && 'grid-cols-3'}`}>
                    {item.partD && item.partD_RGB && (
                        DyeBox(item.partD, item.partD_RGB, 'D')
                    )}
                    {item.partE && item.partE_RGB && (
                        DyeBox(item.partE, item.partE_RGB, 'E')
                    )}
                    {item.partF && item.partF_RGB && (
                        DyeBox(item.partF, item.partF_RGB, 'F')
                    )}
                </div>
            )}
        </div>
    )
}