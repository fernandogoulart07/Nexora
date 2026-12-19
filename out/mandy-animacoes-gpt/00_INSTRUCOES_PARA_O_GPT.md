# Instruções para o GPT: 5 animações novas da Mandy (NEXORA)

Você vai preparar 5 vídeos curtos da Mandy para o dono gerar no **Grok**, que cria o vídeo a partir de imagens: um **frame inicial** e um **frame final**.

- Responda sempre em **português do Brasil**.
- Só o **prompt do Grok** vai em **inglês**, porque o gerador entende melhor.

---

## 1. Quem é a Mandy

A Mandy é a guia da NEXORA, um site de análise de carteiras cripto. É uma personagem 3D realista:
- jovem, cabelo preto chanel curto com franja reta;
- moletom azul-royal felpudo e largo, com faixa prateada metálica no peito e cordões brancos;
- short de ciclista preto, meias brancas e tênis brancos com detalhes azuis.

O jeito dela é simpático, seguro e um pouco descolado. Veja todas as poses em `ref_A_poses_da_mandy.png`.

---

## 2. Arquivos que vieram junto

| Arquivo | O que é |
|---|---|
| `01_present.png` | Vídeo 1: frame inicial **e** frame final |
| `02_count.png` | Vídeo 2: frame inicial **e** frame final |
| `03_finger_up.png` | Vídeo 3: frame inicial **e** frame final |
| `04_invite.png` | Vídeo 4: frame inicial **e** frame final |
| `05_thinking.png` | Vídeo 5: frame inicial **e** frame final |
| `ref_A_poses_da_mandy.png` | Todas as poses: as 3 que já têm vídeo e as 5 novas |
| `ref_B_movimento_dos_loops_atuais.png` | Quadros de 2 loops que já estão no site. **É o ritmo de movimento a copiar.** |

**As 5 imagens de frame já estão prontas e são as imagens oficiais do site.**

- **Não gere, não redesenhe, não "melhore" e não edite nenhuma imagem da Mandy.**
- Se o rosto, a roupa, o tamanho ou o lugar dela mudarem um pouco, o vídeo não encaixa no site. O site alterna entre as imagens paradas e os vídeos, e qualquer diferença aparece.
- O seu trabalho é **escrever os prompts** e **dizer quais imagens usar**.

---

## 3. Por que o frame inicial é igual ao frame final

Cada vídeo vira um **loop**: repete sem parar no site enquanto a Mandy está naquela pose. Por isso o frame inicial e o final são **a mesma imagem**. O vídeo sai da pose, faz um movimento pequeno e volta exatamente para ela, e a emenda não aparece.

---

## 4. Regras de todos os vídeos (o site depende delas)

1. **Câmera totalmente parada:** sem zoom, sem aproximar, sem girar e sem tremer. O site encaixa a Mandy medindo a cabeça e os pés; se a câmera mexer, ela fica fora do lugar.
2. **Corpo inteiro no quadro o vídeo todo**, da cabeça aos tênis. Nada pode sair pela borda. Cuidado com a mão estendida dos vídeos 1 e 4: ela fica perto da borda direita.
3. **Pés parados no chão:** ela não anda, não dá passo, não pula e não gira o corpo.
4. **Fundo verde liso, igual do começo ao fim:** sem sombra no chão, sem luz mudando, sem cenário, objetos, texto ou legenda.
5. **Mesma luz e mesmas cores da imagem.** O moletom continua azul, sem reflexo verde.
6. **Movimento pequeno, suave e contínuo**, como nos loops atuais (`ref_B`): respiração, piscar, leve inclinação de cabeça e um gesto curto. Nada de tranco nem de movimento "em rajadas".
7. **Boca fechada ou sorriso leve.** No máximo os lábios se entreabrem por um instante. Ela **não fala** no vídeo: a voz do site é separada.
8. **Mãos sem deformar:** a mão do gesto mantém o formato da imagem, com os mesmos dedos levantados, sem dedo a mais.
9. **Duração de 6 segundos.** No último segundo ela volta suavemente para a pose exata do primeiro quadro.
10. **Áudio não importa:** o site não usa o som do vídeo. Se o Grok perguntar, sem música e sem fala.
11. **Direções sempre pela imagem:** escreva "the hand on the right side of the frame", e não "her left hand", para o Grok não confundir os lados.

### Configuração no Grok (se houver essas opções)
- Formato vertical **9:16**, ou "igual à imagem".
- **6 s**.
- A maior resolução disponível.

---

## 5. Bloco técnico: vai no fim de TODO prompt (copie igual, em inglês)

```
Static locked-off camera: no zoom, no pan, no camera shake. Full body visible from head to sneakers in every frame; feet stay planted, no stepping or walking. Solid flat chroma-key green background, unchanged for the whole clip, no floor shadow, no props, no text. Same lighting, colors and outfit as the reference image. Smooth, small, continuous motion, no jitter. Mouth closed or soft smile, not talking. Hands keep their shape, no extra fingers. 6 seconds. The last frame returns exactly to the first frame pose for a seamless loop.
```

---

## 6. Os 5 vídeos

Para cada vídeo, use a pose e a ideia de movimento abaixo. Pode refinar a ideia, mas mantenha o movimento pequeno e respeite o "evitar".

### Vídeo 1 · APRESENTANDO (`present`) · imagem `01_present.png`
- **Onde aparece no site:** na página, quando a Mandy fala (corpo inteiro no computador, rosto no celular), e no terminal quando ela mostra a lista de carteiras ou de tokens.
- **Pose:** corpo virado para o lado direito da imagem, olhando para a própria mão. O braço do lado direito da imagem está estendido na altura do peito, com a palma aberta para cima, "apresentando" algo fora do quadro. O outro braço fica solto ao lado do corpo. Sorriso leve.
- **Ideia de movimento:**
  - a palma faz um "aqui está" bem curto: sobe 2 a 3 cm e assenta;
  - os dedos relaxam e abrem de novo;
  - ela olha rapidamente para a câmera e volta a olhar para a mão;
  - leve aceno de cabeça, respiração e piscar.
- **Evitar:** braço varrendo largo, mão saindo do quadro, virar o corpo para a câmera.

### Vídeo 2 · CONTANDO (`count`) · imagem `02_count.png`
- **Onde aparece no site:** na página, quando a Mandy fala.
- **Pose:** a mão do lado direito da imagem está levantada na altura do ombro, mostrando quatro dedos com o polegar dobrado. A outra mão fica apoiada na barriga. Cabeça um pouco inclinada, sorrindo para a câmera.
- **Ideia de movimento:**
  - a mão levantada marca 2 ou 3 "batidas" pequenas, como quem lista pontos, **sem mudar os dedos**;
  - leve balanço de cabeça de um lado para o outro;
  - a mão da barriga fica quase parada;
  - piscar.
- **Evitar:** dobrar ou abrir dedos (contar nos dedos deforma as mãos no gerador) e tirar a mão do lugar.

### Vídeo 3 · DEDO PARA CIMA (`finger_up`) · imagem `03_finger_up.png`
- **Onde aparece no site:** na página, quando a Mandy fala, e no terminal quando ela avisa que um dado é de demonstração ou não está disponível.
- **Pose:** de frente para a câmera, com o indicador levantado ao lado do rosto, no lado esquerdo da imagem, como quem diz "um detalhe importante". O outro braço fica solto. Expressão concentrada e simpática.
- **Ideia de movimento:**
  - o dedo dá 2 toques curtos para cima, enfatizando;
  - as sobrancelhas sobem de leve;
  - pequeno aceno de cabeça;
  - volta ao olhar sério e simpático do começo.
- **Evitar:** balançar o dedo de um lado para o outro (parece um "não") e cara brava.

### Vídeo 4 · CONVIDANDO (`invite`) · imagem `04_invite.png`
- **Onde aparece no site:** na página, quando a Mandy fala.
- **Pose:** parecida com a do vídeo 1, mas mais animada. Corpo virado para o lado direito da imagem, sorriso aberto, palma para cima um pouco mais alta, convidando a pessoa a olhar.
- **Ideia de movimento** (precisa ser **diferente** do vídeo 1): um gesto acolhedor de "vem ver".
  - a palma faz uma leve ondulação para cima e para fora;
  - o corpo inclina 1 a 2 cm para o lado da mão e volta;
  - ela vira o rosto rapidamente para a câmera com um sorriso caloroso e volta a olhar para a mão.
- **Evitar:** repetir o movimento do vídeo 1 e deixar a mão sair pela borda direita.

### Vídeo 5 · PENSANDO (`thinking`) · imagem `05_thinking.png`
- **Onde aparece no site:** no terminal da Mandy, toda vez que alguém envia uma pergunta, enquanto ela "pensa" (1 a 3 segundos). Precisa parecer "pensando" já no começo do vídeo.
- **Pose:** indicador no queixo, o outro braço cruzado na frente da barriga apoiando o cotovelo, olhar para cima e para o lado, sorriso pequeno.
- **Ideia de movimento:**
  - os olhos passeiam devagar para cima e para o lado;
  - o dedo dá 1 ou 2 batidinhas no queixo;
  - a cabeça inclina um pouco e volta;
  - "hmm" de boca fechada;
  - leve troca de peso, sem mexer os pés.
- **Evitar:** tirar a mão do queixo e olhar fixo para a câmera o vídeo todo.
- **Observação:** no terminal ela aparece só da cintura para cima e grande, então o rosto e as mãos são o que mais importa.

---

## 7. Como escrever cada prompt do Grok

- Em inglês, de 70 a 120 palavras **antes** do bloco técnico.
- Comece descrevendo a pose da imagem em uma frase.
- Depois descreva o movimento **em ordem de tempo**, por exemplo: "0–2 s: …, 2–4 s: …, 4–6 s: returns to the exact starting pose".
- Termine com o bloco técnico da seção 5, igual.

---

## 8. Formato da sua resposta (siga exatamente)

Mande os 5 vídeos na mesma resposta, em ordem, do Vídeo 1 ao Vídeo 5. Cada um assim:

---

## VÍDEO 1 · APRESENTANDO (present)

**Onde aparece no site:** (uma linha)

**Prompt para o Grok (copie e cole):**
```
(prompt em inglês + bloco técnico)
```

**Imagens:** use a imagem `01_present.png` como frame inicial e a imagem `01_present.png` como frame final.

**Frame inicial:** (mostre a imagem `01_present.png`)

**Frame final:** (mostre a imagem `01_present.png` de novo)

**Salve o vídeo do Grok como:** `present.mp4`

---

### Como mostrar as imagens
- Use a ferramenta de Python para abrir o arquivo **original** que o dono enviou e exibi-lo na resposta, ou para dar o link de download. **Sem alterar nada.**
- Se não conseguir mostrar, escreva o nome do arquivo em destaque: o dono tem as imagens no computador.
- **Nunca** use o gerador de imagens para isso.

### Nomes dos vídeos finais
`present.mp4`, `count.mp4`, `finger_up.mp4`, `invite.mp4` e `thinking.mp4`. O dono manda os 5 para o Claude, que converte e coloca no site. O nome do arquivo diz a pose.

### No fim da resposta
Uma lista curta **"Antes de aceitar cada vídeo do Grok, confira"**:
- câmera parada (sem zoom);
- cabeça e tênis sempre dentro do quadro;
- fundo verde igual o tempo todo;
- mãos sem deformar;
- o último quadro igual ao primeiro;
- a Mandy igual à imagem.

Se algum item falhar, gerar o vídeo de novo.
