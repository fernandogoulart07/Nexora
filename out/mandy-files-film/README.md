# MANDY FILES (23/12/2026)

Quinta animação da Mandy detetive e a primeira que apresenta a página. Pedido do dono: "Quero um vídeo apresentando o Mandy files dentro do site, aonde tenha uma animação 3d e o site funcionando
juntos, apresentando as funções do site e mostrando os arquivos diários / Deixe claro que haverá arquivos grátis mas que para acessar a maioria precisa ter o suply de 250k de Nexora / A ideia é
levar pessoas ao site para verem os arquivos". 59,2 s, 1920×1080, 60 quadros por segundo, em inglês. `Mandy-Files-en.mp4`. Por ser divulgação da página, o nome, o $NEXORA e o endereço aparecem.

**O que o filme mostra:** a televisão do escritório roda a página de verdade; o que acontece nela acontece na sala. As sete pastas saem da tela e caem na mesa; virar as cartas do caso 003 vira as 25
cartas no ar; a lanterna do caso 004 ilumina o quadro de cortiça; os dois recibos do caso 005 se juntam; o cartaz de caso resolvido sai da tela. Depois: duas gavetas GRÁTIS (002 e 007), 250.000
$NEXORA em cinco pilhas de moedas, cinco cadeados abrindo ("no payment: she only reads the balance"), o calendário virando a folha com arquivos novos, a piscadela e o letreiro com nexorapons.app/mandyfiles.

**Verdade na tela:** a página é a do branch (gravada por `site.js`, sem montagem), os números são os dos casos (`case.json`, tirado de `data/nexora_mandy_files.json`): 25 tokens e nenhum guardado; 5 de
11 carteiras venderam; 0,03243 + 0,02126 = 0,05369 ETH. A carteira que aparece conectada é inventada (`0x1234…5678`): **nunca usar a do dev, que queimou tudo e não tem 250 mil**. A coisa que não é da
página: na abertura o filme pula o meio segundo em que ela fica vazia.

**Voz:** só falas que já estavam gravadas (`VO` e `OFF` em `acting.py`). A cota da ElevenLabs volta por volta de 03/01/2027.

## O que melhorou em relação a THE SUSPECT
- **O site dentro do 3D:** a página é um filme de 60 quadros por segundo na tela de uma televisão, com vidro curvo e reflexo; a luz da página ilumina a sala e o rosto da Mandy.
- **Os dois olhos** refletem a página, cada um seguido quadro a quadro também quando ela pisca (`iris.py` acompanha o movimento da pele em volta).
- **Cenários novos** (`sets.js`): televisão de madeira, luminária verde, pastas que abrem, 25 cartas, quadro de cortiça com fios, recibos, arquivo de aço com cadeados, calendário que rasga, cartaz.
- **Música:** um swing de big band em fá menor, 150 por minuto (1 compasso = 1,6 s; todo corte cai num compasso). Cada pasta, carta, moeda, cadeado e folha do calendário tem a sua nota; fecha com as cinco
  notas que encerram todos os filmes.
- **Enquadramento:** a legenda não passa mais por cima da boca dela.

Ruídos novos, feitos com o mesmo motor dos do site: televisão ligando, pasta caindo na mesa, carta virando, gaveta de aço, cadeado abrindo e caindo, folha rasgando, clique de mouse, recibo colando.
O resto são os da página MANDY FILES e os dos filmes anteriores.

## Gravar de novo
Mesmas pastas do THE BOSS (`NXV_MODELS`, `NXV_BAND`, `NXV_WORK`) e um servidor na raiz do repositório (`python3 -m http.server 8790`).
```
node site.js                        # a página de verdade: 9 trechos em $NXV_WORK/site (DRY=t1,t2 node site.js cards = quadros de teste; POS=1 node site.js dark win = posições, site.json)
python3 face.py gen r1 0 3 (e 1 3, 2 3; r2 a r4); python3 face.py tex r1 0 4 (idem); python3 face.py poses
python3 iris.py r1 .475 .527 .0215; python3 iris.py r1b .694 .535 .0215 23:.660,.522 …   # r1 = um olho, r1b = o outro; quando o olho se perde, dar palpites QUADRO:X,Y
python3 iris.py r2 .238 .452 .029; python3 iris.py r2b .610 .435 .029; python3 iris.py r3 .25 .346 .029; python3 iris.py r3b .627 .315 .029; python3 iris.py r4 .24 .433 .029; python3 iris.py r4b .615 .43 .029
python3 shapes.py; bash build.sh; node info.js      # film.js = film_head + film_scenes + film_tail; times.json = os instantes para a música e os ruídos
python3 score.py; node fx.js; python3 mix.py
node rec.js preview 15,24.9 4       # quadros soltos em $NXV_WORK/prev
node rec.js part 0,1,2 …            # pedaços (CUT em rec.js); nunca o mesmo pedaço em dois processos
node rec.js join
```
