"""What Mandy says in MANDY FILES (22/12/2026). As in the dev map she never says a number: a line is recorded once and the
numbers are on the screen. A line without a recording (ElevenLabs quota back ~03/01/2027) is text only.
Recording: python3 scripts/mandy_tts.py en | pt (key 'mf' of data/voice_lines.json). Lines of dev_lines.py are reused where they
say exactly what the step shows (funded, side, clean, hint). 25/12/2026: the ones marked 'old' were already recorded for the terminal of
the site (same words, same voice), so she says them aloud today; the clip of each one is in scripts/mandy_noir.py (SPOKEN). The owner,
25/12/2026: "algumas falas ja estao no site podem ser colocadas nela": more of them; the ones with 'cut' are one sentence of a longer
recording (scripts/mandy_voice_cuts.py). With the voice on, she begins with the lines that can be heard (nxMfItem, scripts/mandy_files.js).

THE LINES OF A CASE (the owner, the same day: "logo ela tera falas, algumas pre progamadas e algumas adicionadas sempre que tiver um novo
caso, com as falas cobrindo todo o caso"): the groups below are the fixed ones. CASES holds what she says of each case, part by part of its
page, and a new case brings its own: 'start' (when the case opens), 'how' (how it works), 'proof' (the evidence), 'dont' (what we do not
know), 'end' (the last word). A part without lines is silent. They go to the recording queue like the others."""
import re

LANGS = ('en', 'pt')
# p = poses of the terminal bust: [[part of the line, pose], ...]
LINES = {
    'hello': [
        {'old': 1, 'cut': 1, 'p': [[0, 0]], 'en': "Good evening, and welcome.", 'pt': "Boa noite, e seja bem-vindo."},
        {'old': 1, 'cut': 1, 'p': [[0, 3]], 'en': "Open one and follow the money.", 'pt': "Abra uma e siga o dinheiro."},
        {'p': [[0, 0], [.55, 3]], 'en': "The cases of the day are on my desk. Pick one.", 'pt': "Os casos do dia estão na minha mesa. Escolha um."}],
    # who was here before, or comes back from a case to the office
    'again': [
        {'old': 1, 'p': [[0, 0], [.5, 7]], 'en': "Back already? Let's find something interesting.", 'pt': "Voltou rápido! Bora achar alguma coisa interessante."},
        {'old': 1, 'p': [[0, 0], [.5, 4]], 'en': "Welcome back. Where were we?", 'pt': "Que bom que você voltou. Onde a gente parou?"},
        {'p': [[0, 7], [.6, 3]], 'en': "This city never sleeps, and neither do the launches. Pick a case.", 'pt': "Esta cidade não dorme, e os lançamentos também não. Escolha um caso."},
        {'p': [[0, 5], [.5, 4]], 'en': "No red flag, the case stays open. With proof, I close it.", 'pt': "Sem red flag, o caso fica aberto. Com prova, eu fecho."}],
    # the preview of a premium file
    'peek': [
        {'old': 1, 'cut': 1, 'p': [[0, 8]], 'en': "It's a good story.", 'pt': "É uma boa história."},
        {'p': [[0, 4], [.5, 5]], 'en': "This is how the case starts. The rest of the file opens with NEXORA in your wallet.", 'pt': "É assim que o caso começa. O resto do arquivo abre com NEXORA na sua carteira."},
        {'p': [[0, 8], [.5, 3]], 'en': "I can show you the first page. The whole file is for who holds NEXORA.", 'pt': "A primeira página eu mostro. O arquivo inteiro é para quem tem NEXORA."}],
    # The Boss: tap what glows (the other steps use 'funded' and 'side' of dev_lines.py, already recorded)
    'boss_open': [{'p': [[0, 8], [.5, 5]], 'en': "Dozens of devs, and none of them is the boss. Tap what glows and follow the money.", 'pt': "Dezenas de devs, e nenhum deles é o chefe. Toque no que brilha e siga o dinheiro."}],
    'hub_launch': [{'p': [[0, 10]], 'en': "With that money he launches the token and keeps a bag.", 'pt': "Com esse dinheiro ele lança o token e fica com um pacote."}],
    'hub_hand': [{'p': [[0, 8], [.45, 5]], 'en': "He doesn't sell. He hands the whole bag over.", 'pt': "Ele não vende. Ele entrega o pacote inteiro."}],
    'hub_back': [{'p': [[0, 7]], 'en': "And the change goes back to the same wallet.", 'pt': "E o troco volta para a mesma carteira."}],
    'hub_all': [{'p': [[0, 2]], 'en': "Now watch it happen again, and again, and again.", 'pt': "Agora veja isso acontecer de novo, e de novo, e de novo."}],
    # Eighteen Seconds
    'clk_open': [{'p': [[0, 4], [.5, 5]], 'en': "Start the clock. When you think it's time, get out.", 'pt': "Dispare o relógio. Quando achar que é hora, saia."}],
    'clk_run': [{'p': [[0, 8]], 'en': "He holds almost half of everything. Tick, tock.", 'pt': "Ele tem quase metade de tudo. Tique, taque."}],
    'clk_early': [
        {'old': 1, 'p': [[0, 7]], 'en': "Now we're talking.", 'pt': "Agora sim."},
        {'p': [[0, 7]], 'en': "You got out in time. Whoever stayed, did not.", 'pt': "Você saiu a tempo. Quem ficou, não."}],
    'clk_late': [
        {'old': 1, 'p': [[0, 16]], 'en': "The dev sold. This token is out.", 'pt': "O dev vendeu. Esse token tá fora."},
        {'p': [[0, 16]], 'en': "Too late. He was already gone.", 'pt': "Tarde demais. Ele já tinha ido."}],
    'clo_all': [
        {'old': 1, 'p': [[0, 5]], 'en': "Names can be faked. Addresses can't.", 'pt': "Nomes podem ser falsificados. Endereços, não."},
        {'p': [[0, 2]], 'en': "And the same name kept coming, wallet after wallet.", 'pt': "E o mesmo nome continuou saindo, carteira atrás de carteira."}],
    # The Repeat Offender
    'ser_open': [{'p': [[0, 5]], 'en': "Find me one token he kept. Just one.", 'pt': "Ache um token que ele guardou. Só um."}],
    'ser_mid': [
        {'old': 1, 'p': [[0, 16]], 'en': "Red flag: the dev sold.", 'pt': "Alerta: o dev vendeu."},
        {'p': [[0, 4]], 'en': "Sold. Keep looking.", 'pt': "Vendido. Continua procurando."},
        {'p': [[0, 2]], 'en': "This one too.", 'pt': "Esse também."},
        {'p': [[0, 8]], 'en': "Nothing here. Try another.", 'pt': "Nada aqui. Tenta outra."}],
    'ser_all': [{'p': [[0, 16]], 'en': "Not one. He sold every single token.", 'pt': "Nenhum. Ele vendeu todos."}],
    # Clean Hands (opens with 'clean' of dev_lines.py: "The dev never sold. Not one cent.")
    'spr_open': [{'p': [[0, 8]], 'en': "So take my flashlight, and find who did.", 'pt': "Então pega a minha lanterna e acha quem vendeu."}],
    'spr_miss': [
        {'p': [[0, 4]], 'en': "Still holding. Not this one.", 'pt': "Ainda segura. Não é essa."},
        {'p': [[0, 8]], 'en': "This one hasn't moved.", 'pt': "Essa nem se mexeu."}],
    'spr_found': [{'p': [[0, 5]], 'en': "There. This one sold what it got from the dev.", 'pt': "Achou. Essa vendeu o que recebeu do dev."}],
    'spr_all': [
        {'old': 1, 'p': [[0, 8]], 'en': "He spread tokens to other wallets, and they sold.", 'pt': "Ele espalhou tokens em outras carteiras, e elas venderam."},
        {'p': [[0, 7]], 'en': "Some of them are still holding. I keep watching.", 'pt': "Algumas ainda seguram. Eu continuo de olho."}],
    # The Partner
    'sec_open': [{'p': [[0, 8], [.5, 5]], 'en': "Two wallets paid this launch. Which two receipts add up?", 'pt': "Duas carteiras pagaram esse lançamento. Quais dois recibos fecham a conta?"}],
    'sec_wrong': [
        {'p': [[0, 16]], 'en': "Doesn't add up. Try again.", 'pt': "Não fecha. Tenta de novo."},
        {'p': [[0, 8]], 'en': "Close, but no.", 'pt': "Quase, mas não."}],
    'sec_match': [{'p': [[0, 7]], 'en': "To the last cent. The boss and his partner.", 'pt': "Até o último centavo. O chefe e o sócio dele."}],
    'sec_all': [{'p': [[0, 10]], 'en': "And the partner has devs of his own too.", 'pt': "E o sócio também tem os próprios devs."}],
    # The Music Box
    'whl_open': [{'p': [[0, 4], [.5, 5]], 'en': "Watch the order. Then you tell me who buys next.", 'pt': "Olhe a ordem. Depois você me diz quem compra."}],
    'whl_ok': [
        {'old': 1, 'p': [[0, 7]], 'en': "Good pick!", 'pt': "Boa escolha!"},
        {'p': [[0, 7]], 'en': "Right. Now do it again.", 'pt': "Certo. Agora faz de novo."}],
    'whl_all': [{'p': [[0, 2], [.55, 5]], 'en': "You just guessed the market, again and again. Nobody can do that, unless it's a machine.", 'pt': "Você acabou de adivinhar o mercado, várias vezes. Ninguém consegue isso, a não ser que seja uma máquina."}],
    # The Suspect
    'sus_look': [{'old': 1, 'p': [[0, 8]], 'en': "Let me check this dev's wallet.", 'pt': "Deixa eu ver a carteira desse dev."}],
    'sus_open': [{'p': [[0, 8], [.5, 5]], 'en': "Somebody emptied this wallet in one move. Where did it go?", 'pt': "Alguém esvaziou essa carteira de uma vez. Para onde foi?"}],
    'sus_no': [
        {'p': [[0, 8]], 'en': "Empty room. Look at the address again.", 'pt': "Sala vazia. Olha o endereço de novo."},
        {'p': [[0, 4]], 'en': "Not here. Try another door.", 'pt': "Não é aqui. Tenta outra porta."}],
    'cleared': [
        {'old': 1, 'p': [[0, 7]], 'en': "Only clean devs make the NEXORA list.", 'pt': "Só dev limpo entra na lista da NEXORA."},
        {'p': [[0, 7]], 'en': "Cleared. The same rules for everyone, even for us.", 'pt': "Inocente. As mesmas regras para todo mundo, até para nós."}],
    'closed': [
        {'old': 1, 'p': [[0, 4]], 'en': "Here's what I found. The details are on the screen.", 'pt': "Aqui está o que eu encontrei. Os detalhes estão na tela."},
        {'old': 1, 'p': [[0, 4]], 'en': "Done. Take a look at the screen.", 'pt': "Pronto. Dá uma olhada na tela."},
        {'p': [[0, 4]], 'en': "Case closed.", 'pt': "Caso fechado."}],
    # the prize: the case goes on the visitor's record and there is a poster to share
    'won': [
        {'old': 1, 'p': [[0, 7]], 'en': "Love the energy.", 'pt': "Que energia boa."},
        {'p': [[0, 7], [.5, 0]], 'en': "This one goes on your record. Take the poster.", 'pt': "Esse entra na sua ficha. Leva o cartaz."},
        {'p': [[0, 4], [.5, 7]], 'en': "Good work, detective. The poster is yours.", 'pt': "Bom trabalho, detetive. O cartaz é seu."},
        {'old': 1, 'p': [[0, 7]], 'en': "Nice. Keep them coming.", 'pt': "Boa. Pode mandar mais."}],
    'seen': [{'p': [[0, 8]], 'en': "You only watched. Play the scene and the case is yours.", 'pt': "Você só assistiu. Jogue a cena e o caso é seu."}],
    'badge': [{'p': [[0, 0], [.6, 7]], 'en': "Every file on my desk is closed. You are my right hand now.", 'pt': "Todos os arquivos da minha mesa estão fechados. Agora você é meu braço direito."}],
    'still': [
        {'old': 1, 'cut': 1, 'p': [[0, 8]], 'en': "Worth watching, not following yet.", 'pt': "Vale acompanhar, mas ainda não vale seguir."},
        {'p': [[0, 4], [.4, 8]], 'en': "This one stays open. They are still moving, and so am I.", 'pt': "Esse continua aberto. Eles ainda se mexem, e eu também."}],
    # the visitor touches her, copies the link, or comes back after a while (she had fallen asleep)
    'poke': [
        {'old': 1, 'p': [[0, 5], [.55, 7]], 'en': "I asked a whale for trading advice. It just said: keep swimming.", 'pt': "Pedi uma dica de investimento para uma baleia. Ela só disse: continue nadando."},
        {'old': 1, 'p': [[0, 4], [.55, 7]], 'en': "I'm in a serious relationship with the blockchain. It's complicated, but it works.", 'pt': "Estou num relacionamento sério com a blockchain. É complicado, mas funciona."},
        {'old': 1, 'p': [[0, 5], [.6, 7]], 'en': "Why did the smart wallet break up with the meme coin? Too many red flags and not enough liquidity.", 'pt': "Por que a carteira inteligente terminou com a moeda meme? Muitos sinais vermelhos e pouca liquidez."},
        {'old': 1, 'p': [[0, 5]], 'en': "Oh, that's a good one.", 'pt': "Ah, essa é boa."},
        {'old': 1, 'p': [[0, 7]], 'en': "Anytime. I'm right here.", 'pt': "Imagina! Estou bem aqui."}],
    'show': [{'old': 1, 'cut': 1, 'p': [[0, 5]], 'en': "Let me show you.", 'pt': "Vem que eu te mostro."}],
    'mus': [
        {'old': 1, 'p': [[0, 7]], 'en': "This one's my vibe.", 'pt': "Essa é a minha vibe."},
        {'old': 1, 'p': [[0, 7]], 'en': "Turn it up!", 'pt': "Aumenta aí!"}],
    'taste': [{'old': 1, 'p': [[0, 7]], 'en': "Great taste.", 'pt': "Bom gosto, hein."}],
    'back': [{'old': 1, 'p': [[0, 8], [.3, 7]], 'en': "I'm still here. What should we look at next?", 'pt': "Continuo aqui. O que a gente olha agora?"}],
    # the archive (24/12/2026)
    'arc': [
        {'old': 1, 'cut': 1, 'p': [[0, 4]], 'en': "It's old school, and old school never really gets old.", 'pt': "É das antigas, e o que é das antigas nunca envelhece de verdade."},
        {'p': [[0, 3], [.55, 4]], 'en': "Everything in these drawers is closed. The proof stays here.", 'pt': "Tudo nessas gavetas está fechado. A prova fica aqui."},
        {'p': [[0, 5]], 'en': "Closed cases don't disappear. They wait for whoever wants to read.", 'pt': "Caso fechado não some. Ele espera quem quiser ler."}],
    # The Suitcase: the hats on the table
    'cup_open': [{'p': [[0, 8], [.5, 5]], 'en': "The money is under one of the hats. Don't take your eyes off it.", 'pt': "O dinheiro está embaixo de um dos chapéus. Não tire os olhos dele."}],
    'cup_miss': [
        {'p': [[0, 8]], 'en': "Empty. The suitcase already left this one.", 'pt': "Vazio. A mala já saiu daqui."},
        {'p': [[0, 4]], 'en': "Not that hat. Look again.", 'pt': "Não é esse chapéu. Olha de novo."}],
    'cup_ok': [{'p': [[0, 7]], 'en': "Good eye. Now it changes hands, and it goes faster.", 'pt': "Bom olho. Agora ela troca de mão, e vai mais rápido."}],
    'cup_all': [{'p': [[0, 2], [.5, 16]], 'en': "You followed it through three rooms. Now look at how many there were.", 'pt': "Você seguiu a mala por três quartos. Agora veja quantos foram."}],
    # The Fastest Hand: the duel
    'duel_open': [{'p': [[0, 5], [.5, 4]], 'en': "You against the robot. Wait for the bell, and be quick.", 'pt': "Você contra o robô. Espere o sino, e seja rápido."}],
    'duel_win': [{'p': [[0, 7]], 'en': "You were faster this time. It doesn't get tired. Do you?", 'pt': "Dessa vez você foi mais rápido. Ele não cansa. E você?"}],
    'duel_lose': [
        {'p': [[0, 8]], 'en': "It bought before you read the name.", 'pt': "Ele comprou antes de você ler o nome."},
        {'p': [[0, 16]], 'en': "Too slow. The machine is already waiting for you to buy.", 'pt': "Devagar demais. A máquina já está esperando você comprar."}],
    'duel_all': [{'p': [[0, 5], [.5, 8]], 'en': "It does this all day long. Don't race a machine.", 'pt': "Ele faz isso o dia inteiro. Não aposte corrida com máquina."}],
    # The Namesakes: the line-up
    'twin_open': [{'p': [[0, 8], [.5, 5]], 'en': "They all swear they are the real one. Don't look at the name, look at the address.", 'pt': "Todos juram que são o verdadeiro. Não olhe o nome, olhe o endereço."}],
    'twin_miss': [
        {'p': [[0, 4]], 'en': "Same name, another address. A copy.", 'pt': "Mesmo nome, outro endereço. É cópia."},
        {'p': [[0, 8]], 'en': "Another impostor. Read the end of the address.", 'pt': "Mais um impostor. Leia o fim do endereço."}],
    'twin_found': [{'p': [[0, 7]], 'en': "That's the one. The address never lies.", 'pt': "É esse. O endereço nunca mente."}],
    'twin_all': [{'p': [[0, 2]], 'en': "And here is everyone who used those names.", 'pt': "E aqui estão todos que usaram esses nomes."}],
    # The Coin in the Bread
    'bread_open': [{'p': [[0, 8], [.5, 5]], 'en': "There is a coin in this bread. Whoever finds it is lucky all year. Go on, cut a slice.", 'pt': "Tem uma moeda neste pão. Quem acha tem sorte o ano todo. Vai, corta uma fatia."}],
    'bread_miss': [
        {'p': [[0, 4]], 'en': "Just bread. Look at the clock while you cut.", 'pt': "Só pão. Olha o relógio enquanto corta."},
        {'p': [[0, 8]], 'en': "Empty. Somebody was here before you.", 'pt': "Vazia. Alguém passou aqui antes de você."}],
    'bread_left': [{'p': [[0, 7]], 'en': "Good call. Never sit at a table where the baker already ate.", 'pt': "Boa. Nunca se sente à mesa em que o padeiro já comeu."}],
    'bread_none': [{'p': [[0, 16]], 'en': "No coin. The baker took it out before opening the door.", 'pt': "Sem moeda. O padeiro tirou antes de abrir a porta."}],
    'bread_all': [{'p': [[0, 2], [.55, 5]], 'en': "And the next one is already in the oven.", 'pt': "E o próximo já está no forno."}],
}


# what she says of each case: {'012': {'start': [line, …], 'how': […], 'proof': […], 'dont': […], 'end': […]}}. A line is written like the ones above
PARTS = ('start', 'how', 'proof', 'dont', 'end')
CASES = {}


def groups():
    """every group of lines, by the name the page asks for: the fixed ones and, of a case, 'c012_start', 'c012_how'…"""
    return {**LINES, **{f'c{c}_{part}': d[part] for c, d in CASES.items() for part in PARTS if d.get(part)}}


def texts(lang):
    return [ln[lang] for group in groups().values() for ln in group]


def check():
    for lang in LANGS:
        t = texts(lang)
        assert len(set(t)) == len(t), f'fala repetida em {lang}'
    assert all(set(d) <= set(PARTS) for d in CASES.values())
    for ln in (ln for group in groups().values() for ln in group):
        assert not re.search(r'\d', ln['pt'] + ln['en']), ln
        assert all(0 <= p < 18 for _, p in ln['p'])


check()
