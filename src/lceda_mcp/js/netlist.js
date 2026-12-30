// 导出当前工程网表：先等待工程树与画布就绪，再调用 SCH_Netlist.getNetlist
// 参数（__CLI__.args）：netlistType?: string（默认 JLCEDA，可选 Protel2 等）、pageUuid?: string、
// consistencyTimeoutMs?: number
const cliArgs = (typeof __CLI__ !== "undefined" && __CLI__.args) || {};
const netlistType = cliArgs.netlistType || "JLCEDA";

let schematics = [];
for (let i = 0; i < 40; i++) {
  try { await eda.dmt_Project.waitForReady(undefined, 2000); } catch (e) {}
  schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()) || [];
  if (schematics.length && schematics.some((s) => (s.page || []).length)) break;
  await new Promise((r) => setTimeout(r, 500));
}

let target = null;
for (const sch of schematics) {
  for (const page of (sch.page || [])) {
    if (!cliArgs.pageUuid || page.uuid === cliArgs.pageUuid) {
      target = { schematic: sch.name, page };
      break;
    }
  }
  if (target) break;
}
if (!target) throw new Error("NO_SCHEMATIC_PAGE: 工程内没有可用的原理图图页");

const tabId = await eda.dmt_EditorControl.openDocument(target.page.uuid);
if (tabId) await eda.dmt_EditorControl.waitForDocumentReady(tabId);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: cliArgs.consistencyTimeoutMs || 30000 });

const netlist = await eda.sch_Netlist.getNetlist(netlistType);
if (!netlist) throw new Error("EMPTY_NETLIST: 未获取到网表，请检查原理图是否完整");
return {
  netlistType,
  schematic: target.schematic,
  pageName: target.page.name,
  pageUuid: target.page.uuid,
  netlist
};
