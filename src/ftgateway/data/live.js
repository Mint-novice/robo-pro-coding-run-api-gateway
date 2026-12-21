// Evaluated in the ROBO Pro Coding 6.5.4 renderer. Input is JSON data only.
(function live(request) {
  const chunks = window.webpackChunkangular_electron;
  if (!chunks) throw Error('Expected ROBO Pro Coding 6.5.4');
  let load;
  if (!window.__ftgBlockly654) {
    chunks.push([[Symbol()], {}, require => { load = require; }]);
    window.__ftgBlockly654 = load(3375);
  }
  const B = window.__ftgBlockly654;
  // The generator keeps several invisible copies with the same block IDs.
  const workspaces = B.Workspace.getAll().filter(w =>
    w.rendered && !w.isFlyout && !w.isMutator && w.getParentSvg()?.isConnected);
  function read(ws) {
    const xml = B.Xml.workspaceToDom(ws);
    xml.setAttribute('version', '23');
    const blocks = ws.getAllBlocks(false).map(b => ({
      id: b.id, type: b.type, parent: b.getParent()?.id ?? null,
      fields: Object.fromEntries(b.inputList.flatMap(i =>
        i.fieldRow.filter(f => f.name).map(f => [f.name, f.getValue()]))),
    }));
    return {id: ws.id, blocks, xml: B.Xml.domToText(xml)};
  }
  if (request.action === 'read') return workspaces.map(read);
  const ws = workspaces.find(w => w.id === request.workspace);
  if (!ws || ws.options.readOnly) throw Error('Workspace unavailable or read-only');
  if (ws.isDragging()) throw Error('Finish dragging before editing');
  const b = ws.getBlockById(request.block);
  const field = b?.getField(request.field);
  if (!field || !field.EDITABLE || !b.isEditable()) throw Error('Field unavailable or read-only');
  const before = String(field.getValue());
  if (before !== request.expect) throw Error('Stale field value. Read again');
  let value = request.value;
  if (request.action === 'restore') {
    const saved = new DOMParser().parseFromString(request.xml, 'application/xml');
    const old = [...saved.querySelectorAll('block,shadow')].find(n => n.id === b.id);
    const entry = old && [...old.children].find(n =>
      n.localName === 'field' && n.getAttribute('name') === request.field);
    if (!entry || old.getAttribute('type') !== b.type) throw Error('Snapshot field mismatch');
    value = entry.textContent;
  }
  if (typeof value !== 'string') throw Error('Expected a field value');
  b.setFieldValue(value, request.field);
  const after = String(field.getValue());
  if (before === after && before !== value) throw Error('Blockly rejected this value');
  return {workspace: ws.id, block: b.id, field: request.field, before, after};
})
