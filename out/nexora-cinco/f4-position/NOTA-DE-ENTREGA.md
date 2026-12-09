# Inside a Position · nota de entrega

**Arquivos:** `NEXORA-Inside-a-Position.mp4` (1.680 quadros, 56,000 s), `NEXORA-Inside-a-Position.en.srt` (7 blocos) e `NEXORA-Inside-a-Position.X.txt` (post do roteiro sem alteração).

## Corte: versão narrada (take labial pendente)
Não há take com sincronia labial nem rig de visemas nesta sessão, só os loops silenciosos da Mandy.
Nas três falas em quadro, a boca fica atrás de uma guirlanda de papel sanfonado em lavanda e índigo. Ela atravessa a maquete em primeiro plano, levemente desfocada, e retoma o motivo das dobras.
- Os olhos ficam livres: a guirlanda passa logo abaixo deles e sobe para as bordas do quadro.
- A Mandy usa os trechos estáveis dos loops (mãos juntas: quadros 64–128; apontando: 30–76; parada: 31–67), com piscadas e respiração.
- A posição da boca nas mãos juntas foi medida quadro a quadro (casamento de modelo) e entrou no `common/mouth.json`.
- Uma conferência automática percorreu todos os quadros das três falas: 447 quadros, nenhum com a boca descoberta.
- No fim, a guirlanda sobe para fora do quadro e a Mandy fica de frente, com os lábios em repouso.

Trechos que dependem de um take novo com boca:
- cena 1: 0:00.75–0:06.39;
- cena 3: 0:15.90–0:20.03;
- cena 6: 0:45.90–0:50.40.

## Dados (composição simulada, `ROBINHOOD CHAIN · SIMULATED PORTFOLIO`)
| Posição rastreada de Wallet A | Valor | Peso no recorte |
|---|---:|---:|
| Asset A | $240 | 48% |
| Asset B | $120 | 24% |
| Asset C | $90 | 18% |
| Asset D | $50 | 10% |
| **Total** | **$500 TRACKED** | **100%** |

- Somas conferidas por `assert` no `timeline.py`: 240 + 120 + 90 + 50 = 500; 48 + 24 + 18 + 10 = 100. As quatro frações são exatas, sem arredondamento.
- O denominador é sempre o recorte rastreado: `TRACKED PORTFOLIO`, `$500 TRACKED`, `48% OF TRACKED VALUE` e a conta `240 / 500 = 48%`, com `500` sublinhado e `TRACKED TOTAL` por 2,7 s. Nada fala em saldo total da wallet.
- A barra de 100% tem base comum e uma régua de 0 a 100%; cada segmento tem a largura exata da sua fração (576, 288, 216 e 120 px em 1.200 px).
- As peças da bancada também têm largura proporcional ao valor (96, 48, 36 e 20 unidades).
- O cartão `ASSET A · $240 HELD · 48% OF TRACKED VALUE` abre com o total `$500 TRACKED` fixo no canto.
- Asset A é coral nas quatro vistas: peça na mão e na bancada, disco e cartão no mapa, linha da ficha, segmento da barra e cartão. As outras três seguem tons de índigo.
- O verde-lima aparece só em foco e ação: anéis de seleção, luz do vínculo, cursor, sublinhado do denominador e destaque da fatia.

## Imagem
- Maquete editorial em papel artístico: fundo creme com grão, painéis índigo, discos recortados, tiras de papel nos vínculos e sombras curtas entre as camadas.
- Mandy junto da mesa da maquete, com o moletom original contra o papel claro e luz quente de recorte.
- O mapa é feito de discos recortados sobre uma folha. O cartão de Asset A sobe como um pop-up e dobra para a frente, revelando o vínculo `HOLDING LINK` até Wallet A. A origem recua para uma miniatura.
- Na passagem do mapa para a ficha, a câmera gira 25° e se aproxima de Wallet A. A ficha abre por uma dobra central e estabiliza de frente para os números.
- A interface abre e fecha por dobras: ficha, cartão do mapa e cartão de Asset A, que fecha pelo mesmo caminho antes da volta ao mapa.
- No fim, as quatro peças se alinham numa prateleira ao fundo e perdem o foco. Uma folha creme cobre a cena e fica a marca NEXORA em índigo.

## Voz (Brittney, eleven_multilingual_v2, uma tomada WAV por fala)
| Fala | Tomada | Velocidade | Posição | Ritmo |
|---|---|---|---|---|
| 1 (em quadro) | `vo1_a.wav` | 1.0 | 0.75–6.39 s | 170 ppm |
| 2 | `vo2_g.wav` | 0.8 | 7.80–12.31 s | 146 ppm |
| 3 (em quadro) | `vo3_g.wav` | 0.8 | 15.90–20.03 s | 160 ppm |
| 4 | `vo4_g.wav` | 0.8 | 25.00–29.68 s | 141 ppm |
| 5 | `vo5_g.wav` | 0.8 | 35.80–41.33 s | 152 ppm |
| 6 (em quadro) | `vo6_g.wav` | 0.8 | 45.90–50.40 s | 160 ppm |

As seis tomadas foram conferidas pelo Scribe, com o texto exato do roteiro ("240 dollars", "500 dollars", "48%", "asset A", "wallet A").
A fala 1 usa a velocidade 1.0, a única que cabe na janela de 7 s da cena.

## Som
- Trilha original de 94 BPM em Fá maior: marimba macia, graves pequenos, chocalho de papel muito leve e leito suave.
- As quatro peças soam como uma frase de quatro notas (Dó, Lá, Fá, Sol). A frase volta nas peças da bancada, no encaixe da barra e na prateleira final.
- Clique de ponta de madeira nas seleções e nos encaixes; papel no pop-up, nas dobras e na folha final.
- A trilha recua durante a conta. O ponto mais silencioso é a leitura de 48% (26,6–31 s): só o leito, cerca de 15 dB abaixo do resto do filme.
- O toque de papel reservado marca a volta ao ativo (42 s), quando o cartão fecha pelo mesmo caminho.
- Nota final de marimba sobre o logo.
- Voz acima da música durante as palavras: 20,0 / 10,8 / 14,4 / 13,0 / 13,8 / 19,2 dB.
- Cada efeito foi medido contra a música e ficou audível; os efeitos sob as palavras foram baixados para não cobrir a voz.

## Verificação do master
**56,000 s**, 1.680 quadros, H.264 High 1920×1080, 30 fps CFR, yuv420p, BT.709; AAC 48 kHz estéreo.
**−15,2 LUFS** integrados, **−1,6 dBTP**.
Legenda em inglês embutida (mov_text) e queimada em caixa índigo translúcida sobre o papel claro; faststart; decodificação completa sem erros.
- 20 quadros-chave conferidos em tamanho de celular (390 px): a peça na mão e na mesa, o mapa, o cartão dobrado, a miniatura da origem, a ficha abrindo, a soma, a barra, a conta, o cartão de Asset A, a volta ao mapa, a prateleira e a marca.
- A etiqueta `ROBINHOOD CHAIN · SIMULATED PORTFOLIO` fica legível em todas as cenas até a marca. Percentuais, valores, nomes dos ativos e a conta foram aumentados para a leitura no celular.
- Sincronia: as legendas seguem as palavras do WAV final (tempos do Scribe). Os eventos de imagem também: `48%` aparece em "forty-eight", `$500 TRACKED` fecha em "hundred" e o clique na fatia cai em "coral".

## Capa sugerida
0:29–0:31: a barra de 100% com `48% · 24% · 18% · 10%`, `240 / 500 = 48%` com o denominador sublinhado e `$500 TRACKED` no canto, com `ROBINHOOD CHAIN · SIMULATED PORTFOLIO` visível.
