import re
cenas = {
"1 Abertura (8s)": "Você já se perguntou por que o padre troca de roupa mais que influencer em viagem? [pausa] (seco) Eu também não. [pausa] Até descobrir.",
"2 Regra (12s)": "As cores NÃO são escolha do padre. [pausa] Nem do humor dele naquela manhã. [pausa] Estão na Instrução Geral do Missal Romano, número trezentos e quarenta e seis. A Igreja tem um manual de estilo há SÉCULOS. [pausa] (sorrindo) Muito antes de existir paleta de cores no Canva.",
"3 Verde (12s)": "O VERDE é do Tempo Comum, a maior parte do ano. [pausa] É a cor da esperança e do crescimento. [pausa] Se você acha que a missa está sempre verde... [pausa longa] (seco) parabéns: você é um católico de Tempo Comum.",
"4 Roxo (14s)": "O ROXO aparece no Advento e na Quaresma. [pausa] É penitência, preparação e espera. [pausa] E neste domingo começa o Advento. Então não estranhe: [pausa] o padre não virou torcedor de time roxo. [pausa] (sorrindo) A Igreja entrou em modo preparação para o Natal.",
"5 Branco (14s)": "O BRANCO é de festa: Natal, Páscoa, Nossa Senhora e os santos que não foram mártires. [pausa] Lá no Apocalipse, capítulo sete, aparecem os que lavaram suas vestes no sangue do Cordeiro e as deixaram brancas. [pausa longa] Ou seja: [pausa] o único sabão que deixa roupa branca com sangue... [pausa] (sorrindo) é a graça de Deus.",
"6 Vermelho (12s)": "O VERMELHO é sangue e fogo: [pausa] Paixão, Sexta-feira Santa, apóstolos, mártires [pausa] e Pentecostes, quando o Espírito Santo desceu em línguas de fogo. [pausa] É o padre dizendo: [pausa] hoje alguém deu a vida... [pausa] ou hoje o céu pegou fogo.",
"7 Rosa (12s)": "E existe o ROSA. [pausa] Duas vezes por ano: no terceiro domingo do Advento, o Gaudete, e no quarto domingo da Quaresma, o Laetare. [pausa] É a Igreja dizendo: calma, falta pouco. [pausa longa] Então, se você vir o padre de rosa... [pausa] ele NÃO perdeu uma aposta. [pausa] (seco) É liturgia.",
"8 Fechamento (8s)": "Moral da história: [pausa] na missa, até a roupa do padre está pregando. [pausa longa] (sorrindo) E foi assim que eu aprendi. [pausa] Agora você também.",
"9 Pos-creditos (5s)": "(sussurrando) E o preto? [pausa] Existe. Mas fica para outro episódio.",
}
tot_w=0; tot_p=0
for k,t in cenas.items():
    p = t.count("[pausa]")*0.4 + t.count("[pausa longa]")*0.8
    limpo = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", t)
    w = len(re.findall(r"[\wÀ-ú-]+", limpo))
    alvo = float(re.search(r"\((\d+)s\)", k).group(1))
    f150 = w/150*60 + p; f165 = w/165*60 + p
    wpm_nec = w/((alvo-p)/60)
    print(f"{k:22s} palavras={w:3d} pausas={p:.1f}s  dur@165={f165:5.1f}s dur@150={f150:5.1f}s  ppm p/ caber={wpm_nec:4.0f}")
    if not k.startswith("9"):
        tot_w+=w; tot_p+=p
print(f"TOTAL 1-8: palavras={tot_w} pausas={tot_p:.1f}s dur@165={tot_w/165*60+tot_p:.1f}s dur@150={tot_w/150*60+tot_p:.1f}s")
print(f"palavras que cabem em 90s com as pausas: @165={(90-tot_p)/60*165:.0f}  @157={(90-tot_p)/60*157:.0f}")
