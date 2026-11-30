// Utilidades compartilhadas pelas telas.

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function dataHora(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

function hora(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
}

function janelaTexto(j) {
  const alvo = j.prevista || j.prometida;
  const txt = `${hora(alvo.inicio)}–${hora(alvo.fim)}`;
  return j.prevista ? `${txt} (nova previsão; prometido ${hora(j.prometida.inicio)}–${hora(j.prometida.fim)})` : txt;
}

const NOMES_STATUS = {
  CRIADO: "Aguardando saída",
  EM_ROTA: "Em rota",
  ENTREGUE: "Entregue",
  CLIENTE_AUSENTE: "Cliente ausente",
  BAIXA_REJEITADA: "Baixa rejeitada",
  PIN_BLOQUEADO: "PIN bloqueado",
  ATRASO_PREVISTO: "Atraso previsto",
  CONTESTACAO: "Contestação",
};

function selo(codigo) {
  return `<span class="selo ${esc(codigo)}">${esc(NOMES_STATUS[codigo] || codigo)}</span>`;
}

async function api(caminho, { metodo = "GET", headers = {}, json, form } = {}) {
  const opcoes = { method: metodo, headers: { ...headers } };
  if (json !== undefined) {
    opcoes.headers["Content-Type"] = "application/json";
    opcoes.body = JSON.stringify(json);
  } else if (form) {
    opcoes.body = form;
  }
  const r = await fetch(caminho, opcoes);
  let corpo = null;
  try { corpo = await r.json(); } catch (_) { /* sem corpo */ }
  if (!r.ok) {
    let msg = corpo?.detail ?? `Erro ${r.status}`;
    if (Array.isArray(msg)) msg = msg.map(d => `${d.loc?.slice(-1)[0]}: ${d.msg}`).join("; ");
    const erro = new Error(msg);
    erro.status = r.status;
    throw erro;
  }
  return corpo;
}

function aviso(el, tipo, texto) {
  el.classList.remove("oculto", "ok", "erro", "info");
  el.classList.add("aviso", tipo);
  el.textContent = texto;
}

function guardar(chave, valor) {
  try { localStorage.setItem(chave, JSON.stringify(valor)); return true; } catch (_) { return false; }
}

function ler(chave, padrao) {
  try { const v = localStorage.getItem(chave); return v === null ? padrao : JSON.parse(v); } catch (_) { return padrao; }
}
