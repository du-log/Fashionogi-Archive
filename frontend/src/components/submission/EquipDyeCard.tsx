import type { EquipmentDetail } from "./SubmissionPage";

export default function EquipDyeCard( {item} : {item: EquipmentDetail}) {
    return (
        <div className="flex flex-col">
            <div className="grid grid-cols-3 place-items-center">
                {item.partA && item.partA_RGB && (
                    <div className="flex flex-col">
                        <div className="flex gap-3 outline outline-mabi-border outline-offset-1 items-center">
                            <p>A: {item.partA.toUpperCase()}</p>
                            <div className="w-4 h-4 rounded-full" style={{backgroundColor: item.partA}} />
                        </div>
                        <p>{item.partA_RGB}</p>
                    </div>
                )}
                {item.partB && item.partB_RGB && (
                    <div className="flex flex-col">
                        <div className="flex gap-3 outline outline-mabi-border outline-offset-1 items-center">
                            <p>B: {item.partB.toUpperCase()}</p>
                            <div className="w-4 h-4 rounded-full" style={{backgroundColor: item.partB}} />
                        </div>
                        <p>{item.partB_RGB}</p>
                    </div>
                )}
                {item.partC && item.partC_RGB && (
                    <div className="flex flex-col">
                        <div className="flex gap-3 outline outline-mabi-border outline-offset-1 items-center">
                            <p>C: {item.partC.toUpperCase()}</p>
                            <div className="w-4 h-4 rounded-full" style={{backgroundColor: item.partC}} />
                        </div>
                        <p>{item.partC_RGB}</p>
                    </div>
                )}
            </div>
            <div className="grid grid-cols-3 place-items-center">
                {item.partD && item.partD_RGB && (
                    <div className="flex flex-col">
                        <div className="flex gap-3 outline outline-mabi-border outline-offset-1 items-center">
                            <p>D: {item.partD.toUpperCase()}</p>
                            <div className="w-4 h-4 rounded-full" style={{backgroundColor: item.partD}} />
                        </div>
                        <p>{item.partD_RGB}</p>
                    </div>
                )}
                {item.partE && item.partE_RGB && (
                    <div className="flex flex-col">
                        <div className="flex gap-3 outline outline-mabi-border outline-offset-1 items-center">
                            <p>E: {item.partE.toUpperCase()}</p>
                            <div className="w-4 h-4 rounded-full" style={{backgroundColor: item.partE}} />
                        </div>
                        <p>{item.partE_RGB}</p>
                    </div>
                )}
                {item.partF && item.partF_RGB && (
                    <div className="flex flex-col">
                        <div className="flex gap-3 outline outline-mabi-border outline-offset-1 items-center">
                            <p>F: {item.partF.toUpperCase()}</p>
                            <div className="w-4 h-4 rounded-full" style={{backgroundColor: item.partF}} />
                        </div>
                        <p>{item.partF_RGB}</p>
                    </div>
                )}
            </div>
        </div>
    )
}