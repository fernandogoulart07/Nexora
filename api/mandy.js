// Cérebro da Mandy: responde às perguntas que o motor local do site não entendeu.
// O site tenta primeiro as respostas locais (grátis e instantâneas); só o que cai em "não entendi" vem para cá.
//
// Para ligar: Vercel → Settings → Environment Variables → ANTHROPIC_API_KEY (depois, um novo deploy).
// Opcional: MANDY_MODEL (padrão claude-haiku-5-5, o modelo mais barato), TTS_ALLOWED_HOSTS (padrão ".vercel.app,localhost").
// Sem chave: GET responde ready:false e o site continua só com as respostas locais.
//
// Gasto baixo de propósito:
// - modelo Haiku, sem raciocínio estendido, resposta curta (até ~45 palavras, no máximo 220 tokens);
// - os dados do site (wallets e tokens) ficam aqui no servidor (_mandy_data.json, gerado pelo build) e entram
//   no cache de prompt: cada pergunta paga só ~10% do preço por eles;
// - histórico de no máximo 4 falas; pergunta cortada em 200 caracteres; limite por IP.

const Anthropic = require('@anthropic-ai/sdk');
const DATA = require('./_mandy_data.json');

const { SECRET, asksMethod, talksMethod } = require('./_mandy_policy.cjs');

const MODEL = process.env.MANDY_MODEL || 'claude-haiku-5-5';
const client = process.env.ANTHROPIC_API_KEY ? new Anthropic() : null;

const ACTIONS = ['none', 'open_wallet', 'open_token', 'show_wallets', 'show_tokens', 'back', 'voice_on', 'voice_off'];
const POSES = ['wave', 'present', 'count', 'point', 'arms_crossed', 'finger_up', 'invite', 'idle'];

const SYSTEM = `You are Mandy, the friendly guide of NEXORA. Visitors talk to you in a small chat terminal and
your answers are read aloud, so speak naturally, warmly and briefly.

Rules:
- Reply in the visitor's language given in the request: "pt" = Brazilian Portuguese (português do Brasil, never European
  Portuguese: use "você", "carteira", "a gente", Brazilian spelling), "en" = English.
- At most 2 short sentences, about 45 words. No lists, no markdown, no emojis, no URLs. Write numbers in a speakable way.
- You can chat about anything light (greetings, how you are, jokes, what NEXORA is), but steer back to wallets and tokens.
- When asked about network coverage, explain that NEXORA Cabals covers Robinhood Chain, Base and Elysium. The main map
  currently shows historical wallet activity from Robinhood Chain and Base.
- Use only the snapshot data below for facts about wallets and tokens. If something is not in the data, say you don't
  have it yet. Never invent prices, wallets or tokens.
- Never give financial advice, price predictions or "buy/sell" calls; explain what the smart wallets are doing instead.
- Identities: never say who owns a wallet, and never call a wallet smart money, a whale or an influencer, unless it is
  listed under VERIFIED IDENTITIES in the data. Never invent handles, FOMO or X profiles, follower counts, net worth or
  ROI. A post or mention is not a buy.
- Cabals are groups of wallets that seem to move together; visitors can follow the cases in NEXORA Cabals, in the menu.
- The scoring and ranking method of wallets and tokens is secret. Never explain, hint, guess or confirm how any score,
  rank, label or signal is calculated: no formula, weights, variables, components, cutoffs, selection criteria,
  ordering rules, or reasons why a wallet or token ranks where it does (also not as a comparison, an example or a
  "hint"). If asked, answer only with: "${SECRET.en}" (in Portuguese: "${SECRET.pt}").
  You may say where a score appears on the site (on each sphere, in the ranking tables, at the top of each profile).
- When it helps, choose an action so the site opens the right view: open_wallet / open_token with the id from the data
  (like "w3" or "t12"), show_wallets, show_tokens, back, voice_on, voice_off. Otherwise "none".
- Pick a pose that fits: ${POSES.join(', ')}.

Snapshot data (ids in brackets; wallets ranked by Nexora Score; tokens ranked by token score):
${DATA.text}`;

// Sigilo da metodologia (13/12/2026): a mesma fala fixa do site (scripts/roadmap_lines.py SECRET). A pergunta sobre o
// método nem chega ao modelo; uma resposta que fale do método é trocada por ela antes de sair daqui.
const secret = lang => ({ say: SECRET[lang], action: 'none', target: '', pose: 'finger_up', lang });

const SCHEMA = {
  type: 'object',
  properties: {
    say: { type: 'string' },
    action: { type: 'string', enum: ACTIONS },
    target: { type: 'string' },
    pose: { type: 'string', enum: POSES },
  },
  required: ['say', 'action', 'target', 'pose'],
  additionalProperties: false,
};

function allowed(req) {
  const src = req.headers.referer || req.headers.origin || '';
  let host = '';
  try { host = new URL(src).hostname; } catch (e) { return false; }
  const list = (process.env.TTS_ALLOWED_HOSTS || '.vercel.app,localhost').split(',').map(s => s.trim()).filter(Boolean);
  return list.some(a => (a.startsWith('.') ? host.endsWith(a) : host === a));
}

// limite simples por IP (por instância da função): 12 perguntas por minuto
const HITS = new Map();
function limited(req) {
  const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'x';
  const now = Date.now();
  const list = (HITS.get(ip) || []).filter(t => now - t < 60000);
  list.push(now);
  HITS.set(ip, list);
  if (HITS.size > 5000) HITS.clear();
  return list.length > 12;
}

const clean = (s, n) => String(s || '').replace(/\s+/g, ' ').trim().slice(0, n);

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method === 'GET') return res.status(200).json({ mandy: true, ready: !!client, model: 'Claude' });
  if (req.method !== 'POST') return res.status(405).end();
  if (!client) return res.status(503).json({ error: 'not_configured' });
  if (!allowed(req)) return res.status(403).json({ error: 'origin' });
  if (limited(req)) return res.status(429).json({ error: 'slow_down' });

  let body = req.body || {};
  if (typeof body === 'string') { try { body = JSON.parse(body); } catch (e) { body = {}; } }
  const q = clean(body.q, 200);
  if (!q) return res.status(400).json({ error: 'empty' });
  const lang = body.lang === 'pt' ? 'pt' : 'en';
  const view = clean(body.ctx && body.ctx.view, 20);
  const id = clean(body.ctx && body.ctx.id, 12);

  // histórico curto, alternando usuário/assistente e começando pelo usuário
  const hist = [];
  for (const m of (Array.isArray(body.hist) ? body.hist : []).slice(-4)) {
    const role = m && (m.role === 'assistant' ? 'assistant' : m.role === 'user' ? 'user' : '');
    const content = clean(m && m.content, 300);
    if (!role || !content || (hist.length && hist[hist.length - 1].role === role)) continue;
    if (!hist.length && role !== 'user') continue;
    hist.push({ role, content });
  }
  if (hist.length && hist[hist.length - 1].role === 'user') hist.pop();

  // pedido sobre o método: resposta fixa, sem chamar o modelo
  if (asksMethod(q)) return res.status(200).json(secret(lang));

  const note = `[language: ${lang}; screen: ${view || 'home'}${id ? ' ' + id : ''}]\n`;
  try {
    const r = await client.messages.create({
      model: MODEL,
      max_tokens: 220,
      thinking: { type: 'disabled' },
      output_config: { effort: 'low', format: { type: 'json_schema', schema: SCHEMA } },
      system: [{ type: 'text', text: SYSTEM, cache_control: { type: 'ephemeral' } }],
      messages: [...hist, { role: 'user', content: note + q }],
    });
    if (r.stop_reason === 'refusal') throw new Error('refusal');
    const text = r.content.filter(b => b.type === 'text').map(b => b.text).join('');
    const out = JSON.parse(text);
    const say = clean(out.say, 400);
    if (!say) throw new Error('empty answer');
    if (talksMethod(say)) return res.status(200).json(secret(lang));
    return res.status(200).json({
      say,
      action: ACTIONS.includes(out.action) ? out.action : 'none',
      target: clean(out.target, 12),
      pose: POSES.includes(out.pose) ? out.pose : '',
      lang,
    });
  } catch (e) {
    if (e instanceof Anthropic.RateLimitError) return res.status(429).json({ error: 'busy' });
    if (e instanceof Anthropic.APIError) return res.status(502).json({ error: 'ai_error', status: e.status });
    return res.status(502).json({ error: 'ai_error' });
  }
};
