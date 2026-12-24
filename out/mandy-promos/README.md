# Três vídeos curtos para divulgar o MANDY FILES (24/12/2026)

Pedido do dono: 3 vídeos no estilo After Effects, com a estética do MANDY FILES, para posts mais simples durante a semana. Inglês, 1920×1080, 60 qps, sem nome de token.

| Vídeo | Dura | O que conta |
|---|---|---|
| `MANDY-FILES-1-The-Pack-en.mp4` | 15 s | NEW TOKEN. NEW DEV. SAME WOLVES. O Chefão (52 lançamentos), o Sócio (20) e o Reincidente (25 numa semana, saída mais rápida em 5 s). Ela tem a ficha dos três |
| `MANDY-FILES-2-You-Are-The-Detective-en.mp4` | 16,8 s | Sete cenas da página (casos 001 a 007), uma por compasso, com o dedo dela tocando; CASE SOLVED; alguns arquivos grátis, os outros com 250.000 $NEXORA na carteira |
| `MANDY-FILES-3-Look-Closer-en.mp4` | 15,6 s | Três manchetes e o que a lupa acha na letra miúda: NEW DEV → 25º lançamento na semana; DEV SOLD: 0 → deu a 11 carteiras, 5 venderam; $1M VOLUME → 24 carteiras em círculo. "Here's what I found." |

**Fatos:** lidos na blockchain em 24/12/2026 (`data/nexora_mandy_files.json`): casos 001, 003, 004, 005 e 006. O 001 e o 005 crescem todo dia: conferir antes de reaproveitar. Endereço não é pessoa: nunca dizer quem está por trás, nem que o
Sócio é a mesma pessoa que o Chefão, nem quanto alguém ganhou. As carteiras do vídeo 2 são as dos casos 001 e 004 de verdade (a que leva o carimbo SOLD vendeu).

**Cartão final:** `nexorapons.app/mandyfiles` (o dono, 24/12: "ao invés de só o endereço do site tenha junto o /mandyfiles").

**Números que mudam:** nenhum vídeo diz quantos casos ou quantos arquivos grátis existem (o vídeo 2 dizia "seven cases" e "2 files free" e ficou velho no mesmo dia, quando saíram os casos 009 a 011). Os 52 e 20 do vídeo 1 são os mesmos da página em 24/12.

## Como é feito
1. **Tomadas** (`clips.js`, `clip.js`): a Mandy e os lobos do `../mandy-kit/` gravados sem fundo (`F.mt`), uma imagem com transparência por quadro.
2. **Montagem** (`lib.js`, `film.js`, `v1.js`, `v2.js`, `v3.js`): tela 2D em função do segundo; papel cortado, letras Limelight e Special Elite que caem na batida, carimbo gasto, persianas que trocam a cena. Quatro instantes por quadro (desfoque de movimento).
3. **Música** (`band3.py`): um jazz novo para cada um, tocado pelos instrumentos gravados do kit (CC0): 1 tambores e trombones, sol menor, meio tom acima a cada lobo; 2 swing rápido, dó menor, a banda cai nas duas palavras de cada arquivo; 3 na ponta dos pés, ré menor.
   - **Tempo de leitura:** a frase que explica o caso fica inteira na tela por 0,5 s ou mais antes da troca de cena; digitação rápida (`cps` 80 a 110) e, sobre a roupa dela, numa tarja. Conferir no vídeo pronto, não só nas fotos.
4. **Ruídos** (`noises.js`): só os que o kit já tinha, no segundo da imagem. **Mistura** (`mix3.py`): −14 LUFS.

```
source PASTA/env.sh                                        # ver ../mandy-kit/README.md; precisa das tomadas de rosto r3 e k1, k2 do kit e do filme THE PARTNER
for c in boss partner runner wink eyes salute hush glass found lens tap sign; do node clip.js $c; done      # ~1 h com 4 processos (0/4 … 3/4)
python3 band3.py 1; node noises.js 1; python3 mix3.py 1
node rec.js preview 1 0.5,3.2                              # fotos
node rec.js part 1 0/3 & node rec.js part 1 1/3 & node rec.js part 1 2/3; wait; node rec.js join 1
```
