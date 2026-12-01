// Voz neural da Mandy para respostas que não têm gravação.
// Ativa quando houver chave nas variáveis de ambiente da Vercel:
//   AZURE_SPEECH_KEY (+ AZURE_SPEECH_REGION, ex.: eastus)  → vozes neurais da Microsoft (mesmo formato das gravações)
//   ou OPENAI_API_KEY                                        → vozes da OpenAI
// Opcional: TTS_VOICE (Azure padrão en-US-AvaMultilingualNeural; OpenAI padrão nova),
//           OPENAI_TTS_MODEL (padrão gpt-4o-mini-tts), TTS_ALLOWED_HOSTS (padrão ".vercel.app,localhost").
// Sem chave: responde 503 e o site usa a voz do navegador.

const MAX = 480;

function allowed(req) {
  const src = req.headers.referer || req.headers.origin || '';
  let host = '';
  try { host = new URL(src).hostname; } catch (e) { return false; }
  const list = (process.env.TTS_ALLOWED_HOSTS || '.vercel.app,localhost').split(',').map(s => s.trim()).filter(Boolean);
  return list.some(a => (a.startsWith('.') ? host.endsWith(a) : host === a));
}

const esc = s => s.replace(/[<>&'"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', "'": '&apos;', '"': '&quot;' }[c]));

module.exports = async (req, res) => {
  if (req.method !== 'GET') return res.status(405).end();
  const text = String((req.query && req.query.t) || '').trim().slice(0, MAX);
  if (!text) return res.status(400).json({ error: 'texto vazio' });
  if (!allowed(req)) return res.status(403).json({ error: 'origem não permitida' });
  try {
    let audio;
    if (process.env.AZURE_SPEECH_KEY) {
      const region = process.env.AZURE_SPEECH_REGION || 'eastus';
      const voice = process.env.TTS_VOICE || 'en-US-AvaMultilingualNeural';
      const ssml = `<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US"><voice name="${esc(voice)}">${esc(text)}</voice></speak>`;
      const r = await fetch(`https://${region}.tts.speech.microsoft.com/cognitiveservices/v1`, {
        method: 'POST',
        headers: {
          'Ocp-Apim-Subscription-Key': process.env.AZURE_SPEECH_KEY,
          'Content-Type': 'application/ssml+xml',
          'X-Microsoft-OutputFormat': 'audio-24khz-48kbitrate-mono-mp3',
          'User-Agent': 'nexora-tts',
        },
        body: ssml,
      });
      if (!r.ok) throw new Error('azure ' + r.status);
      audio = Buffer.from(await r.arrayBuffer());
    } else if (process.env.OPENAI_API_KEY) {
      const r = await fetch('https://api.openai.com/v1/audio/speech', {
        method: 'POST',
        headers: { Authorization: `Bearer ${process.env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: process.env.OPENAI_TTS_MODEL || 'gpt-4o-mini-tts',
          voice: process.env.TTS_VOICE || 'nova',
          input: text,
          response_format: 'mp3',
        }),
      });
      if (!r.ok) throw new Error('openai ' + r.status);
      audio = Buffer.from(await r.arrayBuffer());
    } else {
      return res.status(503).json({ error: 'voz neural não configurada' });
    }
    res.setHeader('Content-Type', 'audio/mpeg');
    res.setHeader('Cache-Control', 'public, max-age=86400, s-maxage=31536000, immutable');
    return res.status(200).send(audio);
  } catch (e) {
    return res.status(502).json({ error: 'falha na voz neural' });
  }
};
