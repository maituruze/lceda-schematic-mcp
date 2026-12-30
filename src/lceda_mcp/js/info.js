// 读取当前会话的工程结构与关键 API 可用性（只读）
let schematics = [];
for (let i = 0; i < 40; i++) {
  try { await eda.dmt_Project.waitForReady(undefined, 2000); } catch (e) {}
  schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()) || [];
  if (schematics.length) break;
  await new Promise((r) => setTimeout(r, 500));
}
const info = await eda.dmt_Project.getCurrentProjectInfo();
const boards = (await eda.dmt_Board.getAllBoardsInfo()) || [];
return {
  project: {
    uuid: info && info.uuid,
    name: info && info.name,
    friendlyName: info && info.friendlyName,
    description: info && info.description
  },
  boards: boards.map((b) => ({ uuid: b.uuid, name: b.name })),
  schematics: schematics.map((s) => ({
    name: s.name,
    uuid: s.uuid,
    pages: (s.page || []).map((p) => ({ uuid: p.uuid, name: p.name }))
  })),
  api: {
    sourceComponentAdd: typeof eda.sch_SourcePrimitiveComponent?.add === "function",
    sourceWireAdd: typeof eda.sch_SourcePrimitiveWire?.add === "function",
    netLabelAdd: typeof eda.sch_SourcePrimitiveAttribute?.addNetLabel === "function",
    persistBarrier: typeof eda.sch_SourceDocument?.waitForPersistReady === "function",
    consistentBarrier: typeof eda.sch_Document?.waitForAllDocsConsistent === "function",
    drc: typeof eda.sch_Drc?.check === "function"
  }
};
