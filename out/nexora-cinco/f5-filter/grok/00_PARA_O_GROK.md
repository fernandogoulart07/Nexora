# Para o Grok: 4 tomadas cinematográficas do filme "The Filter · 39 of 482" (NEXORA)

## O que fazer

Gere **4 vídeos em 16:9 (horizontal)**, um por vez, na ordem A, B, C e D.

| Tomada | Primeiro quadro | Duração | Salvar como | Entra no filme |
|---|---|---|---|---|
| A · Chuva de lançamentos | `A_chuva.png` | 6 s | `A_chuva.mp4` | 0:00 a 0:06 (abertura) |
| B · Inspeção do contrato | `B_inspecao.png` | 6 s | `B_inspecao.mp4` | 0:22 a 0:28 |
| C · A venda | **sem imagem** (só o texto) | 6 s | `C_venda.mp4` | 0:34 a 0:40 |
| D · A Mandy e os 39 | `D_mandy.png` | 10 s, se tiver; senão 6 s | `D_mandy.mp4` | 0:45 a 0:53 |

- Copie o prompt de cada tomada como está, em inglês (seção 3).
- **16:9 (horizontal)** em todas. A maior resolução que o Grok oferecer.
- O som do Grok não é usado (o filme tem voz e trilha próprias). Pode mandar com ou sem som.
- Se uma tomada sair estranha (mão deformada, rosto diferente, texto na tela), gere de novo. Pode mandar 2 versões da mesma, e eu escolho a melhor emenda.
- Se não gostar de nenhuma versão de uma tomada, ela pode ficar de fora: o filme já tem uma cena gráfica no lugar de cada uma.

---

## 1. O estilo do filme (vale para as 4)

- **Cores da NEXORA:** preto-azulado profundo, azul cobalto e dourado quente. Nada de verde, rosa ou roxo.
- Escuro, com névoa leve e brilho só no que importa (as bolhas de vidro, o laser, o ouro).
- **Câmera lenta e suave:** um movimento só por tomada (avançar devagar, girar pouco em volta), sem cortes, sem tremer, sem zoom rápido.
- **Sem texto, sem números, sem logos, sem pessoas** (a não ser a Mandy na tomada D).
- As bolhas de vidro são os tokens da NEXORA: esferas de vidro com luz por dentro, como no site.

---

## 2. A Mandy (só na tomada D)

`D_mandy.png` usa a **arte oficial da Mandy no site**. Anime a imagem como ela está:
- não redesenhe nem "melhore" a personagem; não mude o rosto, o cabelo, a roupa nem a luz;
- **boca fechada, com sorriso leve** (a voz do filme é separada; boca mexendo ficaria fora de sincronia);
- a mão estendida continua aberta, com a palma para cima e o mesmo formato (sem contar nos dedos, sem abrir e fechar).

**Quem é a Mandy:** personagem 3D realista, jovem, cabelo preto chanel curto com franja reta, moletom azul-royal felpudo e largo com faixa prateada metálica no peito e cordões brancos.

---

## 3. Os 4 prompts (copie e cole)

### TOMADA A · CHUVA DE LANÇAMENTOS
**Primeiro quadro:** `A_chuva.png` · **Duração:** 6 s · **Salvar como:** `A_chuva.mp4`

```
Cinematic night shot over a black, mirror-still sea. Hundreds of small glowing glass orbs float just above the water and rise slowly into the dark sky like lanterns, each lit from inside with cobalt blue or warm gold light. Their reflections shimmer softly on the water. A thin layer of haze glows blue along the horizon. The camera glides slowly forward and slightly upward in one smooth continuous move. Calm, mysterious, premium. Deep blue-black palette with cobalt and gold highlights, shallow depth of field, anamorphic look, subtle film grain. Smooth motion, no cuts. No people, no text, no logos, no stars, no moon, no fireworks.
```

### TOMADA B · INSPEÇÃO DO CONTRATO
**Primeiro quadro:** `B_inspecao.png` · **Duração:** 6 s · **Salvar como:** `B_inspecao.mp4`

```
Macro cinematic shot in a dark room: a single cobalt-blue glass orb rests on a black pedestal. A thin vertical plane of cobalt laser light sweeps slowly through the orb from left to right; wherever the laser passes, a delicate golden lattice of circuitry lights up inside the glass, then fades again behind it. The haze catches the laser beam. The camera slowly orbits about fifteen degrees around the orb in one smooth move. Deep blacks, cobalt and gold only, soft reflections on the floor, shallow depth of field, subtle film grain. No cuts, no text, no hands, no people.
```

### TOMADA C · A VENDA (sem imagem: só o texto)
**Duração:** 6 s · **Salvar como:** `C_venda.mp4`

```
Cinematic extreme close-up in a dark vault. A neat stack of gold coins stands on a thin glowing glass platform, lit by warm golden light from above. The top coin slowly slides off the stack, tips over the edge of the platform and falls away into the darkness below. The moment it falls, the warm gold light turns to a deep alarm red and a thin crack spreads across the glass platform. Slow, smooth, dramatic, photorealistic metal and glass, deep black background, shallow depth of field, subtle film grain. Static camera with a very slow push-in. No hands, no people, no text, no symbols on the coins.
```

### TOMADA D · A MANDY E OS 39
**Primeiro quadro:** `D_mandy.png` · **Duração:** 10 s (se não tiver, 6 s) · **Salvar como:** `D_mandy.mp4`

```
A realistic 3D young woman with a black chin-length bob with straight bangs and a fluffy oversized royal-blue hoodie with a metallic silver chest band and white drawstrings stands on the left of the frame in a dark blue space. Her open palm is extended toward a cloud of softly glowing gold and blue glass orbs floating on the right. She looks at the orbs with a calm, confident closed-mouth smile; the orbs drift slowly and their warm light flickers gently on her face and hand. Halfway through, she turns her head to the camera with the same soft smile, blinks once, then looks back at the orbs. The camera pushes in very slowly in one smooth move. Face, hair, outfit, lighting and colors exactly as in the image. Mouth closed, palm stays open and keeps its shape. Smooth continuous motion, gentle ease-in and ease-out, subtle film grain. No cuts, no text, no extra fingers, no other people.
```

---

## 4. Depois de gerar

Mande os vídeos no chat com os nomes da tabela (`A_chuva.mp4`, `B_inspecao.mp4`, `C_venda.mp4`, `D_mandy.mp4`). Eu faço o resto:
- passo de 24 para 30 quadros por segundo sem tranco;
- igualo a cor ao tom da NEXORA;
- encaixo cada tomada no tempo da voz e da música;
- tiro o som do Grok.
