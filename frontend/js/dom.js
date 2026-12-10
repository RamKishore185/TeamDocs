export const $ = id => document.getElementById(id);
let timer;
export function toast(message) {
  const node = $('toast'); node.textContent = message; node.hidden = false;
  clearTimeout(timer); timer = setTimeout(() => node.hidden = true, 4500);
}
export async function busy(button, action) {
  if (button.disabled) return;
  button.disabled = true;
  try { return await action(); } catch (err) { toast(err.message); }
  finally { button.disabled = false; }
}
export function element(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}
