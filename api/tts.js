// Voz da Mandy nas respostas que não têm gravação (respostas com dados, nomes de tokens, scores...).
// Usa a ElevenLabs com as MESMAS vozes das falas gravadas (scripts/mandy_tts.py):
//   en = Brittney (eleven_flash_v2_5: rápido, metade dos créditos);
//   pt = Jessica com sotaque BRASILEIRO (eleven_v4_turbo + marcação de sotaque; nunca português de Portugal).
//
// Para ligar: Vercel → Settings → Environment Variables → ELEVENLABS_API_KEY (depois, um novo deploy).
// Opcional: TTS_VOICE_EN / TTS_VOICE_PT (ids de voz), TTS_ALLOWED_HOSTS (padrão ".vercel.app,localhost").
// Sem chave: responde 503 e o site fica só no texto (sem voz robótica do navegador).
//
// Custo: cada frase diferente é gerada uma vez; a resposta fica no cache da CDN da Vercel por 1 ano
// (mesma frase = mesmo endereço = grátis). O terminal já limita cada visitante a 100 perguntas/hora.

const MAX = 420;
const VOICES = {
  en: { id: process.env.TTS_VOICE_EN || 'kPzsL2i3teMYv0FxEYQ6', lc: 'en', model: 'eleven_flash_v2_5', pre: '' },
  // a marcação entre colchetes orienta o sotaque e não é lida em voz alta
  pt: { id: process.env.TTS_VOICE_PT || 'cgSgspJ2msm6clMCkdW9', lc: 'pt', model: 'eleven_v4_turbo', pre: '[Brazilian Portuguese accent] ' },
};

function allowed(req) {
  const src = req.headers.referer || req.headers.origin || '';
  let host = '';
  try { host = new URL(src).hostname; } catch (e) { return false; }
  const list = (process.env.TTS_ALLOWED_HOSTS || '.vercel.app,localhost').split(',').map(s => s.trim()).filter(Boolean);
  return list.some(a => (a.startsWith('.') ? host.endsWith(a) : host === a));
}

module.exports = async (req, res) => {
  if (req.method !== 'GET') return res.status(405).end();
  const q = req.query || {};
  const text = String(q.t || '').replace(/\s+/g, ' ').trim().slice(0, MAX);
  const v = VOICES[q.l] || VOICES.en;
  if (!text) return res.status(400).json({ error: 'texto vazio' });
  if (!allowed(req)) return res.status(403).json({ error: 'origem não permitida' });
  const key = process.env.ELEVENLABS_API_KEY;
  if (!key) {
    res.setHeader('Cache-Control', 'no-store');
    return res.status(503).json({ error: 'voz não configurada' });
  }
  try {
    const body = {
      text: v.pre + text,
      model_id: v.model,
      voice_settings: { stability: 0.5, similarity_boost: 0.8, style: 0.1, use_speaker_boost: true },
    };
    if (v.lc) body.language_code = v.lc;
    const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${v.id}?output_format=mp3_44100_64`, {
      method: 'POST',
      headers: { 'xi-api-key': key, 'Content-Type': 'application/json', Accept: 'audio/mpeg' },
      body: JSON.stringify(body),
    });
    if (!r.ok) throw new Error('elevenlabs ' + r.status);
    const audio = Buffer.from(await r.arrayBuffer());
    res.setHeader('Content-Type', 'audio/mpeg');
    res.setHeader('Cache-Control', 'public, max-age=86400, s-maxage=31536000, immutable');
    return res.status(200).send(audio);
  } catch (e) {
    res.setHeader('Cache-Control', 'no-store');
    return res.status(502).json({ error: 'falha na voz' });
  }
};
