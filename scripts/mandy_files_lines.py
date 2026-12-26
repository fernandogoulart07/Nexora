"""What Mandy says in MANDY FILES (22/12/2026). As in the dev map she never says a number: a line is recorded once and the
numbers are on the screen. A line without a recording (ElevenLabs quota back ~03/01/2027) is text only.
Recording: python3 scripts/mandy_tts.py en | pt (key 'mf' of data/voice_lines.json). Lines of dev_lines.py are reused where they
say exactly what the step shows (funded, side, clean, hint). 25/12/2026: the ones marked 'old' were already recorded for the terminal of
the site (same words, same voice), so she says them aloud today; the clip of each one is in scripts/mandy_noir.py (SPOKEN). The owner,
25/12/2026: "algumas falas ja estao no site podem ser colocadas nela": more of them; the ones with 'cut' are one sentence of a longer
recording (scripts/mandy_voice_cuts.py). With the voice on, she begins with the lines that can be heard (nxMfItem, scripts/mandy_files.js).

HER CATCHPHRASES are not here: scripts/mandy_bordoes.py (sacred in the videos, the owner said; mandy_files.py puts them in the groups named there, next to these lines).

THE LINES OF A CASE (the owner, the same day: "logo ela tera falas, algumas pre progamadas e algumas adicionadas sempre que tiver um novo
caso, com as falas cobrindo todo o caso"): the groups below are the fixed ones. CASES holds what she says of each case, part by part of its
page, and a new case brings its own: 'start' (when the case opens), 'how' (how it works), 'proof' (the evidence), 'dont' (what we do not
know), 'end' (the last word). They go to the recording queue like the others, and the page begins to say each one when its recording exists
(until then the fixed lines go on: her mouth never moves for a part that has no voice). Say only what the file proves, and no numbers."""
import re

LANGS = ('en', 'pt')
# p = poses of the terminal bust: [[part of the line, pose], ...]
LINES = {
    'hello': [
        {'old': 1, 'cut': 1, 'p': [[0, 0]], 'en': "Good evening, and welcome.", 'pt': "Boa noite, e seja bem-vindo."},
        {'old': 1, 'cut': 1, 'p': [[0, 3]], 'en': "Open one and follow the money.", 'pt': "Abra uma e siga o dinheiro."},
        {'old': 1, 'cut': 1, 'p': [[0, 3]], 'en': "These are the case files.", 'pt': "Estes são os arquivos dos casos."},
        {'p': [[0, 0], [.55, 3]], 'en': "The cases of the day are on my desk. Pick one.", 'pt': "Os casos do dia estão na minha mesa. Escolha um."}],
    # who was here before, or comes back from a case to the office
    'again': [
        {'old': 1, 'p': [[0, 0], [.5, 7]], 'en': "Back already? Let's find something interesting.", 'pt': "Voltou rápido! Bora achar alguma coisa interessante."},
        {'old': 1, 'p': [[0, 0], [.5, 4]], 'en': "Welcome back. Where were we?", 'pt': "Que bom que você voltou. Onde a gente parou?"},
        {'p': [[0, 7], [.6, 3]], 'en': "This city never sleeps, and neither do the launches. Pick a case.", 'pt': "Esta cidade não dorme, e os lançamentos também não. Escolha um caso."},
        {'p': [[0, 5], [.5, 4]], 'en': "No red flag, the case stays open. With proof, I close it.", 'pt': "Sem red flag, o caso fica aberto. Com prova, eu fecho."}],
    # ---- the first page of MANDY FILES, by context (25/12/2026, the owner: "na pagina inicial crie variacoes de falas para varios contextos"): scripts/mandy_files_hi.js says which one
    # the office, by the clock of the visitor
    'hi_dawn': [
        {'p': [[0, 4], [.4, 7]], 'en': "It's late. Good. That's when the wallets move.", 'pt': "Já é tarde. Ótimo. É nessa hora que as carteiras se mexem."},
        {'p': [[0, 8], [.5, 0]], 'en': "Can't sleep either? Sit down, the lamp is on.", 'pt': "Também não consegue dormir? Senta, o abajur está aceso."},
        {'p': [[0, 4], [.5, 8]], 'en': "Everybody is asleep. Everybody but me, you, and a few wallets.", 'pt': "Todo mundo está dormindo. Menos eu, você e algumas carteiras."}],
    'hi_morn': [
        {'p': [[0, 0], [.5, 4]], 'en': "Good morning. I never left. Coffee first, then the files.", 'pt': "Bom dia. Eu nem saí daqui. Primeiro o café, depois os arquivos."},
        {'p': [[0, 7], [.4, 3]], 'en': "Up early. The night left something on my desk.", 'pt': "Madrugou. A noite deixou uma coisa na minha mesa."},
        {'p': [[0, 0], [.5, 8]], 'en': "Good morning, detective. Let's see who ran away overnight.", 'pt': "Bom dia, detetive. Vamos ver quem fugiu durante a noite."}],
    'hi_noon': [
        {'p': [[0, 0], [.5, 4]], 'en': "Good afternoon. The market is loud. Let's listen to the quiet wallets.", 'pt': "Boa tarde. O mercado está barulhento. Vamos ouvir as carteiras quietas."},
        {'p': [[0, 7], [.5, 3]], 'en': "Afternoon, detective. Pull up a chair.", 'pt': "Boa tarde, detetive. Puxa uma cadeira."},
        {'p': [[0, 5], [.5, 3]], 'en': "You're just in time. I was about to open a drawer.", 'pt': "Chegou na hora certa. Eu ia abrir uma gaveta agora."}],
    'hi_eve': [
        {'p': [[0, 0], [.5, 7]], 'en': "Good evening, detective. The city turned its lights on, and so did I.", 'pt': "Boa noite, detetive. A cidade acendeu as luzes, e eu também."},
        {'p': [[0, 8], [.4, 7]], 'en': "Long day? Mine is just beginning.", 'pt': "Dia longo? O meu está só começando."},
        {'p': [[0, 3], [.5, 4]], 'en': "Take off your coat. Tonight we have work.", 'pt': "Tira o casaco. Hoje à noite tem trabalho."}],
    # back after some days
    'hi_long': [
        {'p': [[0, 8], [.45, 4]], 'en': "It's been a while. The files grew without you.", 'pt': "Faz tempo. Os arquivos cresceram sem você."},
        {'p': [[0, 0], [.4, 3]], 'en': "I kept your chair. Look what happened while you were out.", 'pt': "Guardei a sua cadeira. Olha o que aconteceu enquanto você esteve fora."}],
    # there is a new case on the desk that the visitor has not opened
    'hi_fresh': [
        {'p': [[0, 3], [.5, 5]], 'en': "This one just came in. The ink is still wet.", 'pt': "Este acabou de chegar. A tinta ainda está fresca."},
        {'p': [[0, 3], [.6, 7]], 'en': "New folder on the desk. Nobody has opened it yet. Well, almost nobody.", 'pt': "Pasta nova na mesa. Ninguém abriu ainda. Bom, quase ninguém."},
        {'p': [[0, 8], [.6, 3]], 'en': "Something new came in, and I don't like it. Take a look.", 'pt': "Chegou coisa nova, e eu não gostei. Dá uma olhada."}],
    # the wallet of the visitor opens the premium files
    'hi_key': [
        {'p': [[0, 0]], 'en': "For you, every drawer is open.", 'pt': "Para você, todas as gavetas estão abertas."},
        {'p': [[0, 7], [.4, 3]], 'en': "You have the key. Take any file you want.", 'pt': "Você tem a chave. Pega o arquivo que quiser."}],
    # it does not: the free ones
    'hi_free': [
        {'p': [[0, 4], [.5, 7]], 'en': "The folders with the lock can wait. The free ones are already good trouble.", 'pt': "As pastas com cadeado podem esperar. As grátis já dão um bom trabalho."}],
    # saturday and sunday
    'hi_week': [
        {'p': [[0, 8], [.4, 7]], 'en': "It's the weekend. Nobody told the scammers.", 'pt': "É fim de semana. Ninguém avisou os golpistas."}],
    # 24 to 26 december; 31 december to 2 january
    'hi_xmas': [
        {'p': [[0, 0], [.4, 4]], 'en': "Merry Christmas. The wallets didn't take the day off, so neither did I.", 'pt': "Feliz Natal. As carteiras não tiraram folga, então eu também não."}],
    'hi_year': [
        {'p': [[0, 0], [.55, 8]], 'en': "Happy new year, detective. New calendar, same wallets.", 'pt': "Feliz ano novo, detetive. Calendário novo, as mesmas carteiras."}],
    # back to the office: the case was solved, was left in the middle, was only seen in the preview
    'from_won': [
        {'p': [[0, 7], [.55, 3]], 'en': "One less on my conscience. Which one is next?", 'pt': "Um a menos na minha consciência. Qual é o próximo?"},
        {'p': [[0, 5], [.55, 8]], 'en': "You're getting the hang of this. Should I be worried?", 'pt': "Você está pegando o jeito. Devo me preocupar?"},
        {'p': [[0, 7], [.4, 3]], 'en': "That one is yours. Pick another before the trail gets cold.", 'pt': "Esse é seu. Escolhe outro antes que a pista esfrie."}],
    'from_half': [
        {'p': [[0, 8], [.5, 4]], 'en': "Leaving in the middle? The wallets won't wait.", 'pt': "Saindo no meio? As carteiras não esperam."},
        {'p': [[0, 4], [.55, 7]], 'en': "That folder stays on the desk. You'll be back.", 'pt': "Essa pasta fica na mesa. Você vai voltar."}],
    'from_peek': [
        {'p': [[0, 7], [.55, 4]], 'en': "The first page does that to people. The rest is in the drawer.", 'pt': "A primeira página faz isso com as pessoas. O resto está na gaveta."},
        {'p': [[0, 8], [.4, 3]], 'en': "Not today? There are free files on the desk. Start there.", 'pt': "Hoje não? Tem arquivos grátis na mesa. Começa por eles."}],
    # one case is left; none is left
    'from_last': [
        {'p': [[0, 5], [.5, 7]], 'en': "Only one folder left. Don't leave me hanging.", 'pt': "Só falta uma pasta. Não me deixa na mão."}],
    'from_all': [
        {'p': [[0, 0], [.4, 7]], 'en': "You closed them all. Now you sit on my side of the desk.", 'pt': "Você fechou todos. Agora você senta do meu lado da mesa."},
        {'p': [[0, 7], [.4, 4]], 'en': "Nothing left on your side. I'll call you when the next one falls.", 'pt': "Não sobrou nada do seu lado. Eu te chamo quando cair o próximo."}],
    # the visitor looks at the desk and does nothing
    'wait': [
        {'p': [[0, 4]], 'en': "Take your time. The chain doesn't forget.", 'pt': "Sem pressa. A blockchain não esquece."},
        {'p': [[0, 7], [.55, 5]], 'en': "Close your eyes and point at one. I've started cases with less.", 'pt': "Fecha os olhos e aponta para uma. Já comecei casos com menos."},
        {'p': [[0, 8], [.35, 3]], 'en': "Not sure? Take the one on top. It's on top for a reason.", 'pt': "Na dúvida, pega a de cima. Ela está em cima por um motivo."},
        {'p': [[0, 3], [.5, 5]], 'en': "Every folder here has a scene. You play it, and the chain tells you if you were right.", 'pt': "Cada pasta aqui tem uma cena. Você joga, e a blockchain diz se você acertou."}],
    # the visitor gets to: the open cases, the tokens on watch; looks for a case and finds nothing
    'see_open': [
        {'p': [[0, 4], [.4, 8]], 'en': "These are still moving. That's why the folder is still open.", 'pt': "Estas ainda se mexem. Por isso a pasta continua aberta."}],
    'see_watch': [
        {'p': [[0, 4], [.55, 5]], 'en': "No red flag in these, so far. So far is the important part.", 'pt': "Nenhum red flag nestes, até agora. Até agora é a parte importante."}],
    'nofind': [
        {'p': [[0, 8], [.6, 7]], 'en': "Nothing under that name. Yet.", 'pt': "Nada com esse nome. Ainda."}],
    # the lock of the premium files just opened
    'unlock': [
        {'p': [[0, 5], [.4, 3]], 'en': "Hear that? That was the lock. Go on, open any of them.", 'pt': "Ouviu? Foi a fechadura. Vai, abre qualquer uma."}],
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
    'back': [
        {'old': 1, 'p': [[0, 8], [.3, 7]], 'en': "I'm still here. What should we look at next?", 'pt': "Continuo aqui. O que a gente olha agora?"},
        {'old': 1, 'cut': 1, 'p': [[0, 8]], 'en': "There you are.", 'pt': "Olha você aí."}],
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
# (25/12/2026: the eleven that exist, ready to be recorded; the opening line and the scene of each one are already in LINES)
CASES = {
    '001': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "Everybody watches the dev. I watched the bag. It always walks to the same address.", 'pt': "Todo mundo olha o dev. Eu olhei o pacote. Ele sempre vai parar no mesmo endereço."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "It pays for the launch, it collects the bag, and it takes back the change. Every step has its transaction.", 'pt': "Ela paga o lançamento, recebe o pacote e pega o troco de volta. Cada passo tem a sua transação."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "I know the wallet. I don't know who holds it, and I won't pretend I do.", 'pt': "Eu conheço a carteira. Não sei de quem ela é, e não vou fingir que sei."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "Many names, many throwaway wallets, one cash register. They are still planting, so the file stays open.", 'pt': "Muitos nomes, muitas carteiras descartáveis, um caixa só. Eles continuam plantando, então o arquivo fica aberto."}]},
    '002': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "Almost half of the token was gone before anybody could read the name.", 'pt': "Quase metade do token já tinha dono antes de alguém conseguir ler o nome."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "One purchase inside the launch. One sale, seconds later. In between, you.", 'pt': "Uma compra dentro do lançamento. Uma venda, segundos depois. No meio, você."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "Same name, many wallets. I found no link between them, so I don't claim one.", 'pt': "Mesmo nome, muitas carteiras. Não achei ligação entre elas, então não afirmo nenhuma."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "The name was a copy and the dev was already leaving. Read the address before the chart.", 'pt': "O nome era cópia e o dev já estava de saída. Leia o endereço antes do gráfico."}]},
    '003': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "New name, new picture, new promise. Same wallet, same ending.", 'pt': "Nome novo, imagem nova, promessa nova. Mesma carteira, mesmo final."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "I went through every launch. Not one of them was left with a single token in that wallet.", 'pt': "Eu passei por todos os lançamentos. Em nenhum sobrou um único token naquela carteira."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "I didn't add up what came back from the sales. Until I do, I won't talk about profit.", 'pt': "Eu não somei o que voltou das vendas. Enquanto não somar, não falo em lucro."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "If you want to know how this story ends, look at how the others did. The wallet still launches, so I still watch.", 'pt': "Se você quer saber como essa história termina, veja como terminaram as outras. A carteira continua lançando, então eu continuo olhando."}]},
    '004': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "The dev never sold, and that is true. Now ask where the tokens went.", 'pt': "O dev nunca vendeu, e isso é verdade. Agora pergunte para onde foram os tokens."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "The bag was cut in slices and handed out. Then some of those hands started to sell.", 'pt': "O pacote foi cortado em fatias e distribuído. Depois, algumas dessas mãos começaram a vender."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "Friends, a giveaway, or the same person. The chain shows where the tokens came from, not why.", 'pt': "Amigos, um sorteio ou a mesma pessoa. A blockchain mostra de onde vieram os tokens, não o motivo."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "Clean hands, dirty gloves. Some of those wallets still hold their slice, and I still count them.", 'pt': "Mãos limpas, luvas sujas. Algumas dessas carteiras ainda seguram a fatia, e eu continuo contando."}]},
    '005': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "The same stranger kept showing up in the Boss's launches. So I opened a file for them too.", 'pt': "O mesmo desconhecido sempre aparecia nos lançamentos do Chefão. Então abri um arquivo para essa carteira também."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "Two payments, one sum. That is not a coincidence, that is arithmetic.", 'pt': "Dois pagamentos, uma soma só. Isso não é coincidência, é conta."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "One person with two wallets, or two people with one plan. I can prove the plan, not the person.", 'pt': "Uma pessoa com duas carteiras, ou duas pessoas com um plano. Eu provo o plano, não a pessoa."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "One pays, the other collects. When a wallet pays a launch and another one takes the bag, read both.", 'pt': "Uma paga, a outra recebe. Quando uma carteira paga o lançamento e outra leva o pacote, leia as duas."}]},
    '006': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "Forget how much was traded. Look at who was trading, and in what order.", 'pt': "Esqueça quanto foi negociado. Olhe quem negociava, e em que ordem."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "They take turns like dancers on a music box. When the music stopped, the liquidity left.", 'pt': "Elas se revezam como bailarinas de caixinha de música. Quando a música parou, a liquidez foi embora."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "I can't tell who wound it up, or whether anybody danced along and lost money.", 'pt': "Não sei dizer quem deu corda, nem se alguém entrou na dança e perdeu dinheiro."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "Volume is not people. Count the wallets, not the dollars.", 'pt': "Volume não é gente. Conte as carteiras, não os dólares."}]},
    '007': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "A whole bag leaves the dev's wallet in one move. From outside, it looks exactly like a dump.", 'pt': "Um pacote inteiro sai da carteira do dev de uma vez. De fora, parece exatamente um despejo."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "Nobody holds the key to that address. What goes in never comes out.", 'pt': "Ninguém tem a chave desse endereço. O que entra nunca mais sai."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "This shows what was done. It says nothing about tomorrow, and neither do I.", 'pt': "Isso mostra o que foi feito. Não diz nada sobre amanhã, e eu também não digo."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "I investigated my own house, with the same rules. Not a sale. A fire.", 'pt': "Eu investiguei a minha própria casa, com as mesmas regras. Não foi venda. Foi fogo."}]},
    '009': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "The money you see in the pool is real. Wait a few minutes and look again.", 'pt': "O dinheiro que você vê no pool é real. Espere alguns minutos e olhe de novo."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "Always the same amount, down to the last decimal. That is how I recognized the suitcase.", 'pt': "Sempre o mesmo valor, até a última casa. Foi assim que reconheci a mala."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "I know the suitcase and the rooms it visits. I don't know who carries it.", 'pt': "Eu conheço a mala e os quartos por onde ela passa. Não sei quem carrega."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "Liquidity is only worth something if it stays. Ask who put it there, and whether it can leave.", 'pt': "Liquidez só vale alguma coisa se fica. Pergunte quem colocou, e se ela pode ir embora."}]},
    '010': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "It doesn't read the name, it doesn't look at the picture. It buys because something was born.", 'pt': "Ele não lê o nome, não olha a imagem. Ele compra porque alguma coisa nasceu."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "Always among the first to enter, and it never stays. Whoever comes after pays the bill.", 'pt': "Sempre entre os primeiros a entrar, e nunca fica. Quem chega depois paga a conta."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "I found no link between the robot and the devs. I looked, and I would tell you.", 'pt': "Não achei ligação entre o robô e os devs. Eu procurei, e contaria para você."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "It loses most of the time and keeps going, because it never gets tired. You don't have to run.", 'pt': "Ele perde na maioria das vezes e continua, porque nunca cansa. Você não precisa correr."}]},
    '011': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "A name is free. Anybody can use it, seconds after you.", 'pt': "Nome é de graça. Qualquer um pode usar, segundos depois de você."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "Same name, same day, different owners. Only one of them had real buyers.", 'pt': "Mesmo nome, mesmo dia, donos diferentes. Só um deles tinha compradores de verdade."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "Some copies want to fool you, some only chase the news. On the chain, both look the same.", 'pt': "Algumas cópias querem enganar, outras só correm atrás da notícia. Na blockchain, as duas são iguais."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "Being the real one is not a certificate. But the address is the only thing nobody can copy.", 'pt': "Ser o verdadeiro não é um certificado. Mas o endereço é a única coisa que ninguém copia."}]},
    '012': {
        'how': [{'p': [[0, 8], [.5, 5]], 'en': "The bread was cut before the guests sat down. Look at who was already at the table.", 'pt': "O pão foi cortado antes de os convidados sentarem. Veja quem já estava na mesa."}],
        'proof': [{'p': [[0, 5], [.5, 2]], 'en': "They came in together and they left together, in seconds. After that, the token went on without them.", 'pt': "Entraram juntas e saíram juntas, em segundos. Depois disso, o token seguiu sem elas."}],
        'dont': [{'p': [[0, 4], [.5, 8]], 'en': "I found no link between the launcher and the biggest holders of today. No link found is not the same as no link.", 'pt': "Não achei ligação entre quem lançou e os maiores donos de hoje. Não achar não é o mesmo que não existir."}],
        'end': [{'p': [[0, 4], [.55, 7]], 'en': "The launch was a red flag, and I said so. It was not a proven scam, and I said that too. Case closed.", 'pt': "O lançamento era um red flag, e eu avisei. Não era um golpe provado, e isso eu também disse. Caso fechado."}]}}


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
