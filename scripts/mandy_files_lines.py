"""What Mandy says in MANDY FILES (22/12/2026). As in the dev map she never says a number: a line is recorded once and the
numbers are on the screen. A line without a recording (ElevenLabs quota back ~03/01/2027) is text only.
Recording: python3 scripts/mandy_tts.py en | pt (key 'mf' of data/voice_lines.json). Lines of dev_lines.py are reused where they
say exactly what the step shows (funded, side, clean, hint)."""
import re

LANGS = ('en', 'pt')
# p = poses of the terminal bust: [[part of the line, pose], ...]
LINES = {
    'hello': [
        {'p': [[0, 0], [.55, 3]], 'en': "The cases of the day are on my desk. Pick one.", 'pt': "Os casos do dia estão na minha mesa. Escolha um."},
        {'p': [[0, 7], [.6, 3]], 'en': "This city never sleeps, and neither do the launches. Pick a case.", 'pt': "Esta cidade não dorme, e os lançamentos também não. Escolha um caso."},
        {'p': [[0, 5], [.5, 4]], 'en': "No red flag, the case stays open. With proof, I close it.", 'pt': "Sem red flag, o caso fica aberto. Com prova, eu fecho."}],
    # The Boss: tap what glows (the other steps use 'funded' and 'side' of dev_lines.py, already recorded)
    'boss_open': [{'p': [[0, 8], [.5, 5]], 'en': "Dozens of devs, and none of them is the boss. Tap what glows and follow the money.", 'pt': "Dezenas de devs, e nenhum deles é o chefe. Toque no que brilha e siga o dinheiro."}],
    'hub_launch': [{'p': [[0, 10]], 'en': "With that money he launches the token and keeps a bag.", 'pt': "Com esse dinheiro ele lança o token e fica com um pacote."}],
    'hub_hand': [{'p': [[0, 8], [.45, 5]], 'en': "He doesn't sell. He hands the whole bag over.", 'pt': "Ele não vende. Ele entrega o pacote inteiro."}],
    'hub_back': [{'p': [[0, 7]], 'en': "And the change goes back to the same wallet.", 'pt': "E o troco volta para a mesma carteira."}],
    'hub_all': [{'p': [[0, 2]], 'en': "Now watch it happen again, and again, and again.", 'pt': "Agora veja isso acontecer de novo, e de novo, e de novo."}],
    # Eighteen Seconds
    'clk_open': [{'p': [[0, 4], [.5, 5]], 'en': "Start the clock. When you think it's time, get out.", 'pt': "Dispare o relógio. Quando achar que é hora, saia."}],
    'clk_run': [{'p': [[0, 8]], 'en': "He holds almost half of everything. Tick, tock.", 'pt': "Ele tem quase metade de tudo. Tique, taque."}],
    'clk_early': [{'p': [[0, 7]], 'en': "You got out in time. Whoever stayed, did not.", 'pt': "Você saiu a tempo. Quem ficou, não."}],
    'clk_late': [{'p': [[0, 16]], 'en': "Too late. He was already gone.", 'pt': "Tarde demais. Ele já tinha ido."}],
    'clo_all': [{'p': [[0, 2]], 'en': "And the same name kept coming, wallet after wallet.", 'pt': "E o mesmo nome continuou saindo, carteira atrás de carteira."}],
    # The Repeat Offender
    'ser_open': [{'p': [[0, 5]], 'en': "Find me one token he kept. Just one.", 'pt': "Ache um token que ele guardou. Só um."}],
    'ser_mid': [
        {'p': [[0, 4]], 'en': "Sold. Keep looking.", 'pt': "Vendido. Continua procurando."},
        {'p': [[0, 2]], 'en': "This one too.", 'pt': "Esse também."},
        {'p': [[0, 8]], 'en': "Nothing here. Try another.", 'pt': "Nada aqui. Tenta outra."}],
    'ser_all': [{'p': [[0, 16]], 'en': "Not one. He sold every single token.", 'pt': "Nenhum. Ele vendeu todos."}],
    # Clean Hands (opens with 'clean' of dev_lines.py: "The dev never sold. Not one cent.")
    'spr_open': [{'p': [[0, 8]], 'en': "So take my flashlight, and find who did.", 'pt': "Então pega a minha lanterna e acha quem vendeu."}],
    'spr_miss': [
        {'p': [[0, 4]], 'en': "Still holding. Not this one.", 'pt': "Ainda segura. Não é essa."},
        {'p': [[0, 8]], 'en': "This one hasn't moved.", 'pt': "Essa nem se mexeu."}],
    'spr_found': [{'p': [[0, 5]], 'en': "There. This one sold everything it got from the dev.", 'pt': "Achou. Essa vendeu tudo o que recebeu do dev."}],
    'spr_all': [{'p': [[0, 7]], 'en': "The others are still holding. I keep watching.", 'pt': "As outras ainda seguram. Eu continuo de olho."}],
    # The Partner
    'sec_open': [{'p': [[0, 8], [.5, 5]], 'en': "Two wallets paid this launch. Which two receipts add up?", 'pt': "Duas carteiras pagaram esse lançamento. Quais dois recibos fecham a conta?"}],
    'sec_wrong': [
        {'p': [[0, 16]], 'en': "Doesn't add up. Try again.", 'pt': "Não fecha. Tenta de novo."},
        {'p': [[0, 8]], 'en': "Close, but no.", 'pt': "Quase, mas não."}],
    'sec_match': [{'p': [[0, 7]], 'en': "To the last cent. The boss and his partner.", 'pt': "Até o último centavo. O chefe e o sócio dele."}],
    'sec_all': [{'p': [[0, 10]], 'en': "And the partner has devs of his own too.", 'pt': "E o sócio também tem os próprios devs."}],
    'closed': [{'p': [[0, 4]], 'en': "Case closed.", 'pt': "Caso fechado."}],
    # the prize: the case goes on the visitor's record and there is a poster to share
    'won': [
        {'p': [[0, 7], [.5, 0]], 'en': "This one goes on your record. Take the poster.", 'pt': "Esse entra na sua ficha. Leva o cartaz."},
        {'p': [[0, 4], [.5, 7]], 'en': "Good work, detective. The poster is yours.", 'pt': "Bom trabalho, detetive. O cartaz é seu."}],
    'seen': [{'p': [[0, 8]], 'en': "You only watched. Play the scene and the case is yours.", 'pt': "Você só assistiu. Jogue a cena e o caso é seu."}],
    'badge': [{'p': [[0, 0], [.6, 7]], 'en': "Every file on my desk is closed. You are my right hand now.", 'pt': "Todos os arquivos da minha mesa estão fechados. Agora você é meu braço direito."}],
    'still': [{'p': [[0, 4], [.4, 8]], 'en': "Case closed, but I'm not done with this one.", 'pt': "Caso fechado, mas eu ainda não terminei com esse."}],
}


def texts(lang):
    return [ln[lang] for group in LINES.values() for ln in group]


def check():
    for lang in LANGS:
        t = texts(lang)
        assert len(set(t)) == len(t), f'fala repetida em {lang}'
    for ln in (ln for group in LINES.values() for ln in group):
        assert not re.search(r'\d', ln['pt'] + ln['en']), ln
        assert all(0 <= p < 18 for _, p in ln['p'])


check()
