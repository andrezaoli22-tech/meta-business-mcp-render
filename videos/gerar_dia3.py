# Lote de 30/12
from comum import *
V = {}
V["achou-caro"] = ("balanca","Ela achou caro e o problema não era o preço",[
 c("gancho","Ela disse que achou caro. Mas pagou o dobro na loja do lado. E saiu feliz.",
   T("Ela achou <em>caro</em>.",260,t=0,som="impacto",ate="pagou"), T("E pagou o <em>dobro</em><br>na loja do lado.",260,palavra="pagou",ate="saiu"), T("Saiu <em>feliz</em>.",260,palavra="saiu",som="moeda")),
 c("misterio","Não foi falta de dinheiro. Não foi falta de vontade. Então o que a outra loja mostrou que você não mostrou?",
   S("não foi dinheiro",290,palavra="dinheiro"), S("não foi vontade",390,palavra="vontade"), T("O que a outra loja<br><em>mostrou?</em>",560,palavra="Então")),
 c("virada","Caro é quando o preço aparece sozinho. O valor precisa chegar antes. E ele tem três pesos.",
   T("Preço <em>sozinho</em><br>parece caro.",260,palavra="Caro"), N("3",500,palavra="três",tam=300), S("pesos",840,palavra="pesos")),
 c("pista1","O primeiro peso é o que está incluso. Só o número não diz nada. Diga o que vem junto: o material, o tempo de trabalho, a entrega, o ajuste se não servir. Quem vê tudo entende o total. E para de achar que você está só cobrando pelo nome.",
   S("peso 1 de 3"), T("O que está <em>incluso</em>",palavra="incluso"), L(["🧵 Material","⏱️ Tempo de trabalho","🛵 Entrega","🔁 Ajuste"],["material","tempo","entrega","ajuste"]), T("Quem vê, <em>entende</em>.",1100,palavra="entende",tam=60)),
 c("pista2","O segundo peso é o problema que acaba. Ela não está comparando tecido com tecido. Está comparando com a dor de cabeça. Mostre o antes e o depois de usar o que você faz.",
   S("peso 2 de 3"), T("O problema que <em>acaba</em>",palavra="problema"), C("Só preço","“Vestido sob medida: R$ 380.”",540,palavra="comparando"), C("Com valor","“Sem aperto, sem puxar a barra a festa inteira.”",890,True,palavra="Mostre")),
 c("pista3","O terceiro peso é a segurança. E se não der certo? Se você não responde, ela responde sozinha, e sempre pro lado ruim. Explique a troca, o prazo e quem atende depois da compra.",
   S("peso 3 de 3"), T("A <em>segurança</em>",palavra="segurança"), C("Ela pensa","“E se não der certo?”",540,palavra="certo",mais=-.4), L(["Como é a troca","Qual é o prazo","Quem atende depois"],["troca","prazo","atende"],890)),
 c("pratica","Antes de dar desconto, faz o teste: reescreve o seu último post de preço com os três pesos na frente e o número no final. O preço é o mesmo. O que muda é o que ela enxerga quando chega nele. Testa por uma semana e compara com calma as perguntas que chegam.",
   S("antes do desconto",palavra="desconto"), L(["1. O que vem junto","2. O que resolve","3. O que garante","4. O preço"],["teste","post","pesos","número"],420), T("Mesmo preço.<br><em>Outro olhar.</em>",960,palavra="mesmo")),
 c("revela","Percebeu? Desconto diminui o preço. Explicar aumenta o valor. E só um dos dois deixa o seu lucro inteiro.",
   T("Desconto diminui<br>o <em>preço</em>.",280,palavra="Desconto"), T("Explicar aumenta<br>o <em>valor</em>.",500,palavra="Explicar"), K("lucro",760)),
 cta("O seu preço está chegando sozinho? Comenta valor que eu te mostro como apresentar.","valor","Seu preço chega<br>sozinho?")],
 "Ela achou caro e pagou o dobro na loja do lado. 🤔\n\nMostre o que vem junto, o problema que acaba e a garantia. Depois o preço.\n\nComenta VALOR.\n\n#precificacao #vendas #empreendedorismo #marketingdigital #negocios")

V["sumir-em-janeiro"] = ("calendario","Você já marcou a data em que vai sumir",[
 c("gancho","Você vai sumir em janeiro. A data já está marcada. E quem marcou foi o seu cansaço.",
   T("Você vai <em>sumir</em><br>em janeiro.",260,t=0,som="impacto",ate="data"), T("A data já está<br><em>marcada.</em>",260,palavra="data",ate="quem"), T("Pelo seu<br><em>cansaço.</em>",260,palavra="quem",som="erro")),
 c("misterio","Dezembro foi correria. Vem a primeira semana, você descansa, a segunda, pensa no que postar, e o mês acaba. Como não cair nessa?",
   S("semana 1: descanso",290,palavra="descansa"), S("semana 2: o que postar?",390,palavra="pensa"), S("o mês acabou",490,palavra="acaba",som="erro"), T("Como <em>escapar</em>?",620,palavra="Como")),
 c("virada","Decida agora, em vinte minutos, o que vai sair. Um mês cabe em quatro temas.",
   T("Decida <em>agora</em>.",260,palavra="Decida"), N("20",420,palavra="vinte",tam=260), S("minutos",720,palavra="minutos"), T("1 mês = <em>4 temas</em>",820,palavra="quatro")),
 c("pista1","Semana um: a volta. Conte que está atendendo, os horários, o prazo e o que ainda tem. Muita gente supõe que você está de folga e compra de outro por não saber.",
   S("semana 1 de 4"), T("<em>Voltamos.</em>",palavra="volta"), L(["🕘 Horários","📦 Prazo","✅ O que tem"],["horários","prazo","tem"]), T("Sem aviso, ela<br>compra de <em>outro</em>.",1000,palavra="outro",tam=60)),
 c("pista2","Semana dois: o problema de janeiro. Todo ramo tem um. Calor, material escolar, orçamento apertado, rotina voltando. Escolha o que o seu cliente sente e mostre como você ajuda. Um vídeo simples, falando direto com ele, já resolve essa semana.",
   S("semana 2 de 4"), T("A dor de <em>janeiro</em>",palavra="problema"), L(["☀️ Calor","🎒 Material escolar","💸 Orçamento","⏰ Rotina"],["Calor","material","orçamento","rotina"]), T("Qual é a do<br><em>seu cliente</em>?",1100,palavra="cliente",tam=60)),
 c("pista3","Semana três: a prova. Pegue os pedidos de dezembro e mostre o que ficou bom, com permissão de quem comprou. Semana quatro: o convite. Uma oferta clara, com data pra acabar de verdade.",
   S("semanas 3 e 4"), C("Semana 3: prova","“Olha o que saiu daqui em dezembro.”",340,True,palavra="prova"), C("Semana 4: convite","“Agenda de fevereiro aberta até sexta.”",690,True,palavra="convite"), T("Prazo <em>de verdade</em>.",1040,palavra="verdade")),
 c("pratica","Agora grave duas peças de cada tema num dia só e deixe programado. São oito conteúdos prontos. Se sobrar inspiração, você posta mais. Se faltar, o perfil continua vivo do mesmo jeito. E você descansa sem culpa, porque o trabalho já está feito.",
   S("um dia de gravação",palavra="grave"), N("8",340,palavra="oito",tam=300), S("conteúdos prontos",720,palavra="prontos"), T("Programado.<br><em>Perfil vivo.</em>",860,palavra="vivo")),
 c("revela","Percebeu? Consistência não é postar todo dia no improviso. É decidir antes, pra não depender do humor.",
   T("Consistência<br>não é <em>improviso</em>.",280,palavra="Consistência"), T("É <em>decidir antes</em>.",500,palavra="decidir"), K("humor",700)),
 cta("Seu janeiro já está planejado? Comenta janeiro que eu te mando o roteiro das quatro semanas.","janeiro","Seu janeiro já<br>tem plano?")],
 "Você vai sumir em janeiro. E a data já está marcada. 📅\n\n4 semanas: a volta, a dor do mês, a prova e o convite.\n\nComenta JANEIRO.\n\n#planejamento #conteudo #marketingdigital #empreendedorismo #instagramparanegocios")

V["vendedor-que-nao-trabalha"] = ("rede","Seu melhor vendedor nunca trabalhou pra você",[
 c("gancho","O seu melhor vendedor nunca trabalhou pra você. Não tem salário. E você talvez nem saiba o nome dele.",
   T("Seu <em>melhor vendedor</em><br>não é seu.",260,t=0,som="impacto",ate="salário"), T("Sem <em>salário</em>.",260,palavra="salário",ate="nem"), T("Você sabe<br>o <em>nome</em> dele?",260,palavra="nem",som="subida")),
 c("misterio","Ele fala de você no almoço, no grupo da família, na fila do mercado. Vende sem cartão, sem anúncio, sem desconto. Quem é?",
   S("no almoço",290,palavra="almoço"), S("no grupo da família",390,palavra="grupo"), S("na fila do mercado",490,palavra="fila"), T("<em>Quem é?</em>",620,palavra="Quem",som="subida",tam=110)),
 c("virada","É o cliente que ficou satisfeito. Só que quase ninguém ajuda esse vendedor. E ele precisa de três coisas.",
   T("O cliente<br><em>satisfeito</em>.",260,palavra="cliente"), N("3",500,palavra="três",tam=300), S("coisas",840,palavra="coisas")),
 c("pista1","Primeira: um motivo pra falar. Entregar o combinado agrada, mas não vira assunto. Um bilhete com o nome, uma dica de cuidado, uma embalagem caprichada. É o detalhe que a pessoa conta.",
   S("coisa 1 de 3"), T("Um <em>motivo</em>",palavra="motivo"), L(["✍️ Bilhete com o nome","💡 Dica de cuidado","🎁 Embalagem caprichada"],["bilhete","dica","embalagem"]), T("O detalhe vira<br><em>assunto</em>.",1000,palavra="detalhe",tam=60)),
 c("pista2","Segunda: um pedido. Muita gente indicaria, só não lembrou. Depois da entrega, pergunte se deu tudo certo. Se ela elogiar, peça com naturalidade: conhece alguém que ia gostar também?",
   S("coisa 2 de 3"), T("Um <em>pedido</em>",palavra="pedido"), C("Você","“Chegou tudo certo?”",540,True,palavra="pergunte"), C("Depois do elogio","“Conhece alguém que ia gostar também?”",860,True,palavra="conhece")),
 c("pista3","Terceira: um jeito fácil. Ninguém vai explicar o seu serviço do zero. Deixe um link, um cartão, um post que dá pra encaminhar. Quanto menos esforço pra indicar, mais indicação acontece.",
   S("coisa 3 de 3"), T("Um jeito <em>fácil</em>",palavra="fácil"), L(["🔗 Um link","💳 Um cartão","📤 Um post pra encaminhar"],["link","cartão","post"]), T("Menos esforço,<br><em>mais indicação</em>.",1000,palavra="esforço",tam=60)),
 c("pratica","Faz hoje: escolhe três clientes que compraram neste ano, manda uma mensagem agradecendo, sem vender nada, e pergunta como foi. Se a resposta vier boa, você já sabe qual é o próximo passo.",
   S("faça hoje",palavra="hoje"), N("3",340,palavra="três",tam=300), S("clientes deste ano",700,palavra="ano"), C("Sua mensagem","“Passando só pra agradecer. Como foi pra você?”",840,True,palavra="mensagem")),
 c("revela","Percebeu? Anúncio faz as pessoas verem. Indicação faz as pessoas confiarem. E ela começa no jeito que você trata quem já comprou.",
   T("Anúncio faz <em>ver</em>.",300,palavra="Anúncio"), T("Indicação faz<br><em>confiar</em>.",460,palavra="Indicação"), K("comprou",760)),
 cta("Você já agradeceu seus vendedores? Comenta indica que eu te mostro como pedir indicação sem constranger.","indica","Quem está vendendo<br>por você?")],
 "Seu melhor vendedor nunca trabalhou pra você. 🗣️\n\nDê um motivo, faça o pedido e facilite a indicação.\n\nComenta INDICA.\n\n#indicacao #vendas #clientes #empreendedorismo #marketingdigital")

V["menos-opcoes"] = ("cardapio","Quanto mais você oferece, menos ela compra",[
 c("gancho","Você criou mais opções pra vender mais. E foi aí que ela parou de comprar.",
   T("Mais opções<br>pra <em>vender mais</em>.",260,t=0,som="impacto",ate="foi"), T("E ela<br><em>parou</em> de comprar.",260,palavra="foi",som="erro")),
 c("misterio","Ela abre o cardápio, rola, rola, pergunta qual é a diferença, diz que vai pensar e some. Se tinha de tudo, o que faltou?",
   S("ela rola a tela",290,palavra="rola"), S("“qual a diferença?”",390,palavra="diferença"), S("“vou pensar”",490,palavra="pensar",som="erro"), T("O que <em>faltou</em>?",620,palavra="faltou",mais=-.6)),
 c("virada","Faltou ajudar a escolher. Muita opção vira trabalho. E três ajustes resolvem.",
   T("Faltou ajudar<br>a <em>escolher</em>.",260,t=0), N("3",500,palavra="três",tam=300), S("ajustes",840,palavra="ajustes")),
 c("pista1","Primeiro: mostre um destaque. Qual é o mais pedido de verdade? Coloque na frente, com nome e foto. Quem está em dúvida quer um ponto de partida, não uma lista com quarenta itens.",
   S("ajuste 1 de 3"), T("Um <em>destaque</em>",palavra="destaque"), C("No topo do cardápio","“O mais pedido: comece por aqui.”",540,True,palavra="frente",mais=-.3), T("Um ponto de <em>partida</em>.",890,palavra="partida",tam=60), S("não 40 itens",1040,palavra="quarenta")),
 c("pista2","Segundo: agrupe por momento, e não por nome técnico. Pra presentear, pra você, pra festa. Ela sabe a ocasião, mesmo sem saber o produto. Assim a escolha começa pela vida dela.",
   S("ajuste 2 de 3"), T("Agrupe por <em>momento</em>",palavra="agrupe"), L(["🎁 Pra presentear","🙋 Pra você","🎉 Pra festa"],["presentear","você","festa"]), T("Ela sabe a <em>ocasião</em>.",1000,palavra="ocasião",tam=60)),
 c("pista3","Terceiro: ofereça três caminhos. Um simples, um completo e um no meio, com a diferença dita em uma linha cada. Comparar três é rápido. Comparar doze dá vontade de deixar pra depois. E o que fica pra depois quase sempre fica sem venda.",
   S("ajuste 3 de 3"), T("Três <em>caminhos</em>",palavra="caminhos"), L(["Simples: o essencial","Do meio: o mais pedido","Completo: com tudo"],["simples","meio","completo"],destaque=1), T("3 é rápido.<br><em>12 adia.</em>",1000,palavra="doze",tam=64)),
 c("pratica","Não precisa apagar nada. O catálogo completo continua lá pra quem quiser. O que muda é a porta de entrada: a primeira coisa que ela vê já vem organizada, e a resposta no atendimento também. Uma pergunta sobre a ocasião, e depois só duas sugestões.",
   S("não apague nada",palavra="apagar"), T("O que muda é a<br><em>porta de entrada</em>.",palavra="porta"), C("No atendimento","“É pra presente ou pra você?”",640,True,palavra="atendimento"), T("Depois, <em>2 opções</em>.",980,palavra="atendimento",mais=.3,tam=60)),
 c("revela","Percebeu? Variedade mostra o que você sabe fazer. Organização faz a pessoa decidir. E venda é decisão.",
   T("Variedade <em>mostra</em>.",300,palavra="Variedade"), T("Organização faz<br><em>decidir</em>.",460,palavra="Organização"), K("decisão",760)),
 cta("Seu cardápio ajuda ou atrapalha? Comenta menu que eu te mostro como organizar.","menu","Seu catálogo ajuda<br>a escolher?")],
 "Você criou mais opções e ela parou de comprar. 🧾\n\nUm destaque, grupos por momento e três caminhos.\n\nComenta MENU.\n\n#vendas #cardapio #empreendedorismo #marketingdigital #negocios")

V["voce-nao-existe"] = ("busca","Tem gente te procurando e você não aparece",[
 c("gancho","Tem alguém procurando exatamente o que você vende, agora. E a busca responde que você não existe.",
   T("Alguém está<br><em>te procurando.</em>",260,t=0,som="impacto",ate="busca"), T("E você<br><em>não existe.</em>",260,palavra="busca",som="erro")),
 c("misterio","A pessoa digita bolo, manicure, conserto, com o nome do bairro. Aparece todo mundo, menos você. Mesmo com o perfil cheio. Por quê?",
   S("bolo",290,palavra="bolo"), S("manicure",390,palavra="manicure"), S("conserto",490,palavra="conserto"), T("Todo mundo,<br><em>menos você.</em>",600,palavra="menos"), N("?",860,palavra="quê",tam=200)),
 c("virada","Porque a busca lê palavras. E o seu perfil fala em charada. Ajuste três lugares.",
   T("A busca lê<br><em>palavras</em>.",260,palavra="busca"), N("3",500,palavra="três",tam=300), S("lugares",840,palavra="lugares")),
 c("pista1","Primeiro: o campo do nome, aquele em negrito. Só a marca não ajuda quem nunca ouviu falar de você, porque ninguém pesquisa um nome que não conhece. Escreva o nome e o que você faz. Por exemplo: Lia, bolos em Santos.",
   S("lugar 1 de 3"), T("O campo do <em>nome</em>",palavra="campo"), C("Ninguém acha","“Lia Atelier ✨”",540,palavra="marca"), C("Dá pra achar","“Lia · Bolos em Santos”",860,True,palavra="exemplo"), S("o que faz + onde",1150,palavra="Santos")),
 c("pista2","Segundo: a bio. Frase de efeito é bonita, mas ninguém pesquisa frase de efeito. Diga o produto, pra quem e a região, com as palavras que o cliente usaria pra procurar.",
   S("lugar 2 de 3"), T("A <em>bio</em>",palavra="bio"), C("Charada","“Transformando momentos em memórias.”",540,palavra="efeito",mais=-.3,som="erro"), C("Clara","“Bolos de festa sob encomenda. Entrego em Santos.”",890,True,palavra="produto")),
 c("pista3","Terceiro: as legendas e a localização. Legenda que diz só amei não ensina nada sobre você. Escreva o que aparece no vídeo, o serviço e o bairro, e marque o local no post.",
   S("lugar 3 de 3"), T("Legenda e <em>local</em>",palavra="legendas"), C("Antes","“Amei! 😍”",540,palavra="amei",mais=-.3), C("Depois","“Bolo de festa de chocolate, entregue no Gonzaga.”",860,True,palavra="Escreva"), S("📍 marque o local",1200,palavra="marque")),
 c("pratica","Depois faz o teste: pede pra um amigo procurar pelo que você vende, sem digitar o nome da sua marca. Se você não aparecer, ajuste as palavras e repita daqui a alguns dias. Não é mágica e não é da noite pro dia. É clareza, pra quem procura e pra quem lê.",
   S("faça o teste",palavra="teste"), T("Busque <em>sem o nome</em><br>da marca",palavra="procurar"), L(["Ajuste as palavras","Espere uns dias","Teste de novo"],["ajuste","repita","dias"],640), T("Não é mágica,<br>é <em>clareza</em>.",1100,palavra="mágica",tam=60)),
 c("revela","Percebeu? Perfil bonito agrada quem já chegou. Perfil claro é encontrado por quem ainda não te conhece.",
   T("Bonito agrada<br>quem <em>chegou</em>.",280,palavra="bonito"), T("Claro traz quem<br><em>não te conhece</em>.",500,palavra="claro",tam=62), K("conhece",760)),
 cta("Seu nome no perfil diz o que você faz? Comenta busca que eu te ajudo a escrever o seu.","busca","Dá pra te<br>encontrar?")],
 "Tem alguém procurando o que você vende. E você não aparece. 🔎\n\nAjuste o campo do nome, a bio, a legenda e a localização.\n\nComenta BUSCA.\n\n#seo #instagramparanegocios #marketinglocal #empreendedorismo #alcance")

# conferido nos quadros: título sobre o cenário perde leitura, então vira selo
import re
for slug,v in V.items():
    for cena in v[2]:
        for it in cena.get("visual",[]):
            if it["tipo"]=="titulo" and it["top"]>=850:
                it["tipo"]="selo"; it["texto"]=re.sub(r"<[^>]+>","",it["texto"].replace("<br>"," ")); it["top"]+=60
def cena_(slug,cid): return next(y for y in V[slug][2] if y["id"]==cid)["visual"]
a=cena_("achou-caro","pista2"); a[2]["top"]=600; a[3]["top"]=950
a=cena_("voce-nao-existe","pista2"); a[2]["top"]=530; a[3]["top"]=930
cena_("voce-nao-existe","pista3")[-1]["top"]=1270
a=cena_("voce-nao-existe","misterio"); a[:]=[x for x in a if x["tipo"]!="numero"]

cena_("sumir-em-janeiro","pratica")[-1]["top"]=800
gravar(V)
