# NEXORA: continuar em outra sessão

Cole isto no começo da nova conversa: "Leia CONTINUAR.md e CLAUDE.md do repo fernandogoulart07/nexora, branch mandy-video, e continue as tarefas pendentes. Responda sempre em português do Brasil."

## Onde está o trabalho
- Repo: `fernandogoulart07/nexora`, branch **`mandy-video`** (vira o preview da Vercel). **Não fazer push na `main`** sem o dono autorizar.
- Build: `python3 -I scripts/build_site.py scripts/base_index.html index.html`
  (módulos em ordem: mandy_links, galaxy, mandy_voice, radio, perf, polish, mandy_video, i18n_site, limits)
- O CLAUDE.md do repo tem o histórico das fases (Fase M: vídeos da Mandy; Fase N: idiomas).

## Já feito
- Mandy em vídeo (loops com transparência, WebGL): idle (1_em_repouso), wave (2_saudação), listening (3_escuta), point (4_indicação).
  Conversor: `python3 scripts/mandy_loops.py <pasta com vídeos>` (os nomes dos arquivos precisam bater com as poses: idle, wave, listening, point...).
- Seletor de idioma EN/PT (`scripts/i18n_site.py`, traduções em `scripts/i18n/pt.py`).
- Vozes ElevenLabs (falas gravadas antes): EN = Brittney (`kPzsL2i3teMYv0FxEYQ6`), PT = Jessica (`cgSgspJ2msm6clMCkdW9`), modelo eleven_multilingual_v2.
  Gravar: `python3 scripts/mandy_tts.py en|pt [--dry]`. A chave da API fica nos segredos do ambiente (o proxy injeta), nunca no chat.
- **Limite do terminal: 100 perguntas/hora (provisório)** e contador zerado (chave `nx_q1` → `nx_q2`), em `scripts/limits.py`.

## Feito em 03/12/2026 (2ª sessão)
- Sotaque: PT agora é a **Raquel**, voz nativa brasileira (tag `rq1`), sem `language_code`; 83 falas regravadas.
- Contorno: luz de recorte do shader passou para dentro da silhueta + borda do alfa suavizada (`mandy_video.py`);
  conversor com `refine_edge` (encolhe 1 px + esfuma) para os próximos vídeos.
- Voz nas respostas com dados: `api/tts.js` com ElevenLabs (mesmas vozes, cache na CDN), texto longo dividido em frases.

## Pendente
1. **Dono:** pôr `ELEVENLABS_API_KEY` em Vercel → Settings → Environment Variables e fazer um novo deploy (sem isso,
   as respostas com dados continuam só em texto). Atenção ao gasto do plano Creator (~126 mil créditos/mês).
2. Se o dono não gostar da Raquel: amostras de outras brasileiras no CLAUDE.md (Fase N); trocar `id`/`tag` em
   `scripts/mandy_tts.py` e `TTS_VOICE_PT` (ou o padrão em `api/tts.js`), e regravar.
3. Seguir trocando as outras poses por vídeo conforme o dono enviar (reconverter as 4 atuais se ele reenviar os
   originais, para pegar o `refine_edge`); levar o preview para o site oficial só quando ele aprovar.

## Testes
- Servidor local com suporte a Range que também rode `api/tts.js` (Node: `NODE_USE_ENV_PROXY=1`, chave falsa: o proxy injeta),
  Playwright com `?mvforce`, clicar na página para iniciar, `#mtog` liga a Mandy, `#mandy` abre o terminal, `#mtin` pergunta.
