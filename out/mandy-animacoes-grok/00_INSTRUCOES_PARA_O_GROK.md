# Para o Grok: 5 animações da Mandy (NEXORA)

## O que fazer

Gere **5 vídeos de 6 segundos**, um para cada imagem enviada junto com este arquivo.

- Cada vídeo **começa e termina na mesma imagem**: use a imagem indicada como **primeiro quadro** e também como **último quadro**.
- Use o **prompt pronto** de cada vídeo (seção 4). Copie como está, em inglês.
- Faça **um vídeo por vez**, na ordem: Vídeo 1, Vídeo 2, Vídeo 3, Vídeo 4 e Vídeo 5.

---

## 1. As imagens

| Imagem | Vídeo | Primeiro quadro | Último quadro | Salvar como |
|---|---|---|---|---|
| `01_present.png` | 1 · Apresentando | `01_present.png` | `01_present.png` | `present.mp4` |
| `02_count.png` | 2 · Contando | `02_count.png` | `02_count.png` | `count.mp4` |
| `03_finger_up.png` | 3 · Dedo para cima | `03_finger_up.png` | `03_finger_up.png` | `finger_up.mp4` |
| `04_invite.png` | 4 · Convidando | `04_invite.png` | `04_invite.png` | `invite.mp4` |
| `05_thinking.png` | 5 · Pensando | `05_thinking.png` | `05_thinking.png` | `thinking.mp4` |

**As imagens são a arte oficial da Mandy no site.** Anime a imagem do jeito que ela está:
- não redesenhe nem "melhore" a personagem;
- não mude o rosto, o cabelo, a roupa, a luz, o tamanho ou o lugar dela no quadro.

O site troca entre a imagem parada e o vídeo, e qualquer diferença aparece na troca.

**Quem é a Mandy:** personagem 3D realista, jovem, cabelo preto chanel curto com franja reta, moletom azul-royal felpudo e largo com faixa prateada metálica no peito e cordões brancos, short de ciclista preto, meias brancas e tênis brancos com detalhes azuis. Jeito simpático, seguro, um pouco descolado.

---

## 2. Regras de todos os vídeos (o site depende delas)

1. **Câmera travada:** o mesmo enquadramento do primeiro ao último quadro, sem zoom, sem aproximar, sem girar e sem tremer.
2. **Corpo inteiro sempre no quadro**, do topo do cabelo aos tênis. A mão estendida dos vídeos 1 e 4 fica perto da borda direita e não pode sair dela.
3. **Pés parados no mesmo lugar:** ela não anda, não dá passo, não pula e não gira o corpo.
4. **Fundo verde liso e igual o tempo todo:** sem sombra no chão, sem luz mudando, sem cenário, sem objetos e sem texto.
5. **Luz e cores iguais às da imagem.** O moletom continua azul, sem reflexo verde.
6. **Boca fechada, com sorriso leve.** Ela não fala no vídeo: a voz do site é separada e uma boca falando ficaria fora de sincronia.
7. **Sem som, sem música, sem cortes e sem câmera lenta.**

---

## 3. Táticas para a animação ficar fluida (já estão nos prompts)

1. **Primeiro quadro igual ao último.** É o que fecha o loop: no site o vídeo repete sem parar, e a emenda some.
2. **Um gesto principal por vídeo.** Em volta dele, só movimentos secundários: respirar, piscar, uma leve inclinação de cabeça. Vários gestos ao mesmo tempo deformam as mãos e o vídeo não volta à pose.
3. **Movimento pequeno.** Poucos centímetros. Gesto grande parece robótico em loop e cansa quem vê repetir.
4. **Entrada e saída suaves (ease-in / ease-out).** Todo movimento começa devagar, ganha velocidade e desacelera antes de parar. Nada começa nem para de repente.
5. **Ida e volta pelo mesmo caminho, como um pêndulo.** Tudo o que sai da pose volta para ela pelo caminho que fez.
6. **Linha do tempo fixa de 6 s:**
   - 0 a 1 s: só respiração (o vídeo "acorda" a partir da imagem);
   - 1 a 4 s: o gesto principal;
   - 4 a 5 s: volta suave para a pose;
   - 5 a 6 s: a pose do começo, quase parada, só respirando. **É nesse último segundo que o loop emenda.**
7. **Olhos abertos no começo e no fim.** Piscar só no meio do vídeo. Se ela piscar no fim, o olho "abre de repente" quando o loop recomeça.
8. **A mão do gesto mantém o formato.** Sem contar nos dedos, sem abrir e fechar a mão: é onde o gerador mais erra.
9. **Movimento contínuo e uniforme.** Cada quadro se mexe um pouquinho, em 24 quadros por segundo. Sem trancos, sem movimento "em rajadas" e sem pausas congeladas no meio.
10. **Tecido e cabelo acompanham o corpo** com atraso leve (o moletom balança um pouco depois do braço) e **assentam de volta** no lugar da imagem.

---

## 4. Os 5 prompts (copie e cole)

### VÍDEO 1 · APRESENTANDO
**Primeiro quadro:** `01_present.png` · **Último quadro:** `01_present.png` · **Salvar como:** `present.mp4`

```
A realistic 3D young woman with a black chin-length bob with straight bangs, a fluffy oversized royal-blue hoodie with a metallic silver chest band and white drawstrings, black bike shorts, white socks and white-and-blue chunky sneakers stands on a flat green screen. Her body is turned toward the right side of the frame; the arm on the right side of the frame is extended at chest height with the palm open and facing up, presenting something off-screen. She looks at her hand with a soft closed-mouth smile.
0-1 s: she only breathes softly.
1-2.5 s: her open palm drifts up a few centimeters and settles, a calm "here it is" gesture; the hoodie sleeve follows slightly.
2.5-4 s: she glances at the camera with a friendly smile, blinks once, gives a tiny nod, then looks back at her hand.
4-5 s: the hand eases back to its exact starting height.
5-6 s: she holds the exact starting pose, only breathing, eyes open.
Camera locked off and perfectly still, same framing and zoom in every frame. Full body always in frame from hair to sneakers, feet planted in place. Flat evenly lit chroma-key green background, identical in every frame. Face, hair, outfit, lighting and colors exactly as in the image. Slow, smooth, continuous motion with gentle ease-in and ease-out, small amplitude, 24 fps, no stutter. Mouth closed. The last frame matches the first frame exactly for a seamless loop. No camera movement, no cuts, no text, no props, no floor shadow, no extra fingers.
```

### VÍDEO 2 · CONTANDO
**Primeiro quadro:** `02_count.png` · **Último quadro:** `02_count.png` · **Salvar como:** `count.mp4`

```
A realistic 3D young woman with a black chin-length bob with straight bangs, a fluffy oversized royal-blue hoodie with a metallic silver chest band and white drawstrings, black bike shorts, white socks and white-and-blue chunky sneakers stands on a flat green screen. The hand on the right side of the frame is raised beside her shoulder showing four fingers with the thumb folded; her other hand rests on her belly. Her head is slightly tilted and she smiles at the camera.
0-1 s: she only breathes softly, keeping eye contact.
1-4 s: the raised hand makes three small, rhythmic beats forward and back, like listing points, keeping exactly four fingers up the whole time; her head sways gently from side to side with the beats; she blinks once around 2.5 s. The hand on her belly stays still.
4-5 s: hand and head ease back to their exact starting positions.
5-6 s: she holds the exact starting pose, only breathing, eyes open.
Camera locked off and perfectly still, same framing and zoom in every frame. Full body always in frame from hair to sneakers, feet planted in place. Flat evenly lit chroma-key green background, identical in every frame. Face, hair, outfit, lighting and colors exactly as in the image. Slow, smooth, continuous motion with gentle ease-in and ease-out, small amplitude, 24 fps, no stutter. Mouth closed in a soft smile. The last frame matches the first frame exactly for a seamless loop. No camera movement, no cuts, no text, no props, no floor shadow, no finger counting, no extra fingers.
```

### VÍDEO 3 · DEDO PARA CIMA
**Primeiro quadro:** `03_finger_up.png` · **Último quadro:** `03_finger_up.png` · **Salvar como:** `finger_up.mp4`

```
A realistic 3D young woman with a black chin-length bob with straight bangs, a fluffy oversized royal-blue hoodie with a metallic silver chest band and white drawstrings, black bike shorts, white socks and white-and-blue chunky sneakers stands on a flat green screen, facing the camera. Her index finger is raised next to her face on the left side of the frame, as if pointing out an important detail; her other arm hangs relaxed. Focused but friendly expression.
0-1 s: she only breathes softly.
1-3 s: the raised index finger makes two short, gentle upward taps for emphasis while her eyebrows lift slightly and she gives a small nod.
3-4 s: a small confident closed-mouth smile; she blinks once.
4-5 s: finger, eyebrows and head ease back to the exact starting position and expression.
5-6 s: she holds the exact starting pose, only breathing, eyes open.
Camera locked off and perfectly still, same framing and zoom in every frame. Full body always in frame from hair to sneakers, feet planted in place. Flat evenly lit chroma-key green background, identical in every frame. Face, hair, outfit, lighting and colors exactly as in the image. Slow, smooth, continuous motion with gentle ease-in and ease-out, small amplitude, 24 fps, no stutter. Mouth closed. The last frame matches the first frame exactly for a seamless loop. No camera movement, no cuts, no text, no props, no floor shadow, no finger wagging side to side, no extra fingers.
```

### VÍDEO 4 · CONVIDANDO
**Primeiro quadro:** `04_invite.png` · **Último quadro:** `04_invite.png` · **Salvar como:** `invite.mp4`

```
A realistic 3D young woman with a black chin-length bob with straight bangs, a fluffy oversized royal-blue hoodie with a metallic silver chest band and white drawstrings, black bike shorts, white socks and white-and-blue chunky sneakers stands on a flat green screen. Her body is turned toward the right side of the frame with a bright open smile; the arm on the right side of the frame is raised with the palm up, warmly inviting the viewer to take a look.
0-1 s: she only breathes softly.
1-2.5 s: a welcoming "come, take a look" gesture: her upper body leans one or two centimeters toward her hand while the palm lifts gently and drifts slightly outward, keeping the same hand shape.
2.5-4 s: she turns her face briefly toward the camera with a warm smile, blinks once, then looks back at her hand.
4-5 s: her upper body returns upright and the palm eases back to its exact starting height.
5-6 s: she holds the exact starting pose, only breathing, eyes open.
Camera locked off and perfectly still, same framing and zoom in every frame. Full body always in frame from hair to sneakers, feet planted in place; the extended hand never leaves the frame. Flat evenly lit chroma-key green background, identical in every frame. Face, hair, outfit, lighting and colors exactly as in the image. Slow, smooth, continuous motion with gentle ease-in and ease-out, small amplitude, 24 fps, no stutter. Mouth closed in a smile. The last frame matches the first frame exactly for a seamless loop. No camera movement, no cuts, no text, no props, no floor shadow, no extra fingers.
```

### VÍDEO 5 · PENSANDO
**Primeiro quadro:** `05_thinking.png` · **Último quadro:** `05_thinking.png` · **Salvar como:** `thinking.mp4`

```
A realistic 3D young woman with a black chin-length bob with straight bangs, a fluffy oversized royal-blue hoodie with a metallic silver chest band and white drawstrings, black bike shorts, white socks and white-and-blue chunky sneakers stands on a flat green screen. Her index finger rests on her chin; her other arm is folded across her waist supporting the elbow. Her eyes look up toward the upper right of the frame with a small thoughtful smile: she is thinking.
0-1 s: she breathes softly; her eyes drift slowly a little higher, already pensive.
1-2.5 s: her index finger taps her chin gently twice; her head tilts slightly.
2.5-4 s: a soft closed-mouth "hmm"; a tiny shift of weight from one hip to the other while both feet stay planted; she blinks once.
4-5 s: eyes, head and hips ease back to the exact starting position; the finger stays on her chin the whole time.
5-6 s: she holds the exact starting pose, only breathing, eyes open.
Camera locked off and perfectly still, same framing and zoom in every frame. Full body always in frame from hair to sneakers, feet planted in place. Flat evenly lit chroma-key green background, identical in every frame. Face, hair, outfit, lighting and colors exactly as in the image. Slow, smooth, continuous motion with gentle ease-in and ease-out, small amplitude, 24 fps, no stutter. Mouth closed. The last frame matches the first frame exactly for a seamless loop. No camera movement, no cuts, no text, no props, no floor shadow, no extra fingers.
```

---

## 5. Para quem está gerando: como escolher e mandar

### Configuração (se o Grok tiver essas opções)
- Vertical **9:16**, ou "igual à imagem".
- **6 segundos**.
- A maior qualidade disponível.
- Se houver modos, use o que deixa escrever o prompt (Custom / Personalizado) ou o Normal. Modos tipo "Fun" exageram o movimento.
- Se não houver campo de **último quadro**, gere só com o primeiro: o loop é fechado depois, na hora de pôr no site.

### Escolher o melhor
- **Gere 2 a 4 versões de cada vídeo** e fique com a mais suave. O Grok muda bastante de uma geração para outra.
- **Assista repetindo** (em loop) antes de escolher. Se der um "pulo" na hora que recomeça, descarte.
- **Descarte o vídeo se:**
  - a câmera aproximou ou mexeu;
  - a cabeça ou os tênis saíram do quadro;
  - o fundo mudou de cor ou ganhou sombra;
  - a mão deformou ou ganhou dedo;
  - o rosto ou a roupa mudaram;
  - o movimento saiu em trancos;
  - ela abriu a boca como se falasse.

### Mandar
- Baixe o **arquivo original** do vídeo. Não grave a tela, não corte, não ponha filtro nem música.
- Dê os nomes da tabela: `present.mp4`, `count.mp4`, `finger_up.mp4`, `invite.mp4` e `thinking.mp4`. Se o nome vier diferente, é só dizer qual é qual.
- Mande os 5 juntos ou um de cada vez para o Claude encaixar no site.
