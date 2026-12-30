// 把指定原理图图页导出为 PNG（无头会话）；args: schematic?, page?, width?, fileName?
const cliArgs = (typeof __CLI__ !== "undefined" && __CLI__.args) || {};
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
    const okSch = !cliArgs.schematic || sch.name === cliArgs.schematic;
    const okPage = !cliArgs.page || page.name === cliArgs.page;
    if (okSch && okPage) { target = { sch, page }; break; }
  }
  if (target) break;
}
if (!target) throw new Error("NO_MATCHING_PAGE: 未找到指定原理图图页");
const tabId = await eda.dmt_EditorControl.openDocument(target.page.uuid);
if (tabId) await eda.dmt_EditorControl.waitForDocumentReady(tabId);
try { await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }); } catch (e) {}

const resolution = cliArgs.width ? { width: cliArgs.width } : undefined;
let file = null;
for (let i = 0; i < 10; i++) {
  file = await eda.sch_ManufactureData.getPngFile(cliArgs.fileName || target.page.name || "schematic", resolution);
  if (file) break;
  await new Promise((r) => setTimeout(r, 1000));
}
if (!file) throw new Error("PNG_EXPORT_FAILED: getPngFile 未返回文件");
const b64 = await new Promise((resolve, reject) => {
  const reader = new FileReader();
  reader.onload = () => resolve(String(reader.result).split(",")[1] || "");
  reader.onerror = () => reject(reader.error || new Error("FileReader error"));
  reader.readAsDataURL(file);
});
return { name: file.name || "schematic.png", size: file.size || 0, b64 };
