export const MAX_BYTES = 5 * 1024 * 1024;
export const API = (import.meta.env?.VITE_API_BASE_URL || '').replace(/\/$/, '');
export function validateFile(file) {
  if (!file) return 'Select a PDF first.';
  if (!/\.pdf$/i.test(file.name)) return 'Only PDF files are supported.';
  if (!file.size || file.size > MAX_BYTES) return 'Choose a non-empty PDF up to 5 MB.';
  return '';
}
export function assessmentUrl(type) {
  return `${API}/assess${type ? `?${new URLSearchParams({insurance_type:type})}` : ''}`;
}
export async function assess(file,type,token,signal) {
  const body = new FormData(); body.append('file',file);
  const response = await fetch(assessmentUrl(type),{method:'POST',body,signal,headers:{'X-Demo-Token':token}});
  const data = await response.json().catch(()=>null);
  if(!response.ok) throw new Error(typeof data?.detail==='string'?data.detail:`Assessment failed (HTTP ${response.status}).`);
  if(!data || data.status!=='success') throw new Error('Unexpected API response.');
  return data;
}
export function downloadJson(data) {
  const href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
  const link=document.createElement('a'); link.href=href; link.download='underwriting-review.json'; link.click(); setTimeout(()=>URL.revokeObjectURL(href),1000);
}
