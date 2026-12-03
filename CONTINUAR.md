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

## Pendente (último pedido do dono)
1. **Nunca usar português de Portugal.** A Jessica às vezes soa lusitana. Testar: tirar o `language_code`, ou usar o modelo eleven_v3 com indicação de sotaque brasileiro, ou outra voz brasileira; depois regravar as falas PT (mudar a tag `js1` para uma nova, por causa do cache imutável).
2. **Suavizar o contorno feio em volta da Mandy.** Causa vista no print: o "rim light" do shader desenha uma linha clara de 1 px em volta do corpo.
   - Em `scripts/mandy_video.py`: baixar ou zerar os alfas de `rc`/`rw` no `LOOK` (hoje .4 a .95) e suavizar a borda do alfa (média dos vizinhos).
   - Em `scripts/mandy_loops.py`: depois do chromakey, encolher o alfa 1 px e borrar de leve (feather), e reconverter os 4 vídeos.
   - Vídeos originais: o dono precisa reenviar (1_em_repouso, 2_saudação, 3_escuta, 4_indicação), já que os uploads ficam nesta sessão.
3. **"Quero ouvir ela falando muito, e às vezes ela para de falar."** Hoje só as frases gravadas têm voz; as respostas dinâmicas do terminal ficam mudas.
   Ideia: função `api/tts.js` na Vercel chamando a ElevenLabs com cache na CDN (o dono põe `ELEVENLABS_API_KEY` nas variáveis da Vercel). Investigar também por que a fala corta no meio.
4. Seguir trocando as outras poses por vídeo conforme o dono enviar; levar o preview para o site oficial só quando ele aprovar.

## Testes
- Servidor local com suporte a Range, Playwright com `?mvforce`, clicar na página para iniciar, `#mtog` liga a Mandy, `#mandy` abre o terminal.
