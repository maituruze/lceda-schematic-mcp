// 执行嘉立创原生原理图 DRC/ERC 检查（逐页激活后检查，详细模式返回违规数组）
// 参数（__CLI__.args）：pageUuid?: string（只检查指定页）、consistencyTimeoutMs?: number
const cliArgs = (typeof __CLI__ !== "undefined" && __CLI__.args) || {};

let schematics = [];
for (let i = 0; i < 40; i++) {
  try { await eda.dmt_Project.waitForReady(undefined, 2000); } catch (e) {}
  schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()) || [];
  if (schematics.length && schematics.some((s) => (s.page || []).length)) break;
  await new Promise((r) => setTimeout(r, 500));
}

const pages = [];
for (const sch of schematics) {
  for (const page of (sch.page || [])) {
    pages.push({ schematic: sch.name, page });
  }
}
if (!pages.length) throw new Error("NO_SCHEMATIC_PAGE: 工程内没有可用的原理图图页");

const results = [];
for (const item of pages) {
  if (cliArgs.pageUuid && item.page.uuid !== cliArgs.pageUuid) continue;
  const entry = {
    schematic: item.schematic,
    pageName: item.page.name,
    pageUuid: item.page.uuid,
    violations: [],
    error: null
  };
  try {
    const tabId = await eda.dmt_EditorControl.openDocument(item.page.uuid);
    if (tabId) await eda.dmt_EditorControl.waitForDocumentReady(tabId);
    await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: cliArgs.consistencyTimeoutMs || 30000 });
    const raw = await eda.sch_Drc.check(true, false, true);
    entry.violations = Array.isArray(raw) ? raw : (raw ? [raw] : []);
  } catch (e) {
    entry.error = String((e && e.message) || e);
  }
  results.push(entry);
}
return { pages: results };
