# Roteiros dos vídeos 2 a 5 do primeiro lote (cada um vira videos/<slug>/roteiro.json)
import json, pathlib
def T(texto, top=260, **k): return {"tipo":"titulo","texto":texto,"top":top,**k}
def S(texto, top=260, **k): return {"tipo":"selo","texto":texto,"top":top,**k}
def C(nome, texto, top, nosso=False, **k): return {"tipo":"card","nome":nome,"texto":texto,"top":top,"nosso":nosso,**k}
def L(linhas, top, **k): return {"tipo":"lista","linhas":linhas,"top":top,**k}
def N(texto, top, **k): return {"tipo":"numero","texto":texto,"top":top,**k}
def K(palavra, top=700, **k): return {"tipo":"confete","palavra":palavra,"top":top,**k}
def cena(i, fala, *visual, **k): return {"id":i,"fala":fala,"visual":list(visual),**k}

V = {}
V["madrugada"] = ("madrugada", "Tem alguém no seu perfil às 2h da manhã", [
 cena("gancho","Tem alguém no seu perfil às duas da manhã. Com o cartão na mão. E você está dormindo.",
   T("Tem <em>alguém</em><br>no seu perfil.",250,t=0,som="impacto",ate="Com"), N("02:13",300,palavra="duas",ate="Com"), T("Com o cartão<br><em>na mão.</em>",260,palavra="Com",som="moeda"), S("e você está dormindo",540,palavra="você")),
 cena("misterio","Ela não vai te chamar. Não vai comentar. E amanhã cedo, talvez nem lembre o seu nome. Então, o que faz essa pessoa comprar sozinha?",
   S("não vai chamar",290,palavra="chamar",som="erro"), S("não vai comentar",390,palavra="comentar",som="erro"), S("pode esquecer você",490,palavra="nome",mais=-.3,som="erro"),
   T("O que faz ela<br><em>comprar sozinha?</em>",620,palavra="Então")),
 cena("virada","Não é desconto. Não é sorte. Seu perfil precisa vender enquanto você não está lá. E para isso ele tem que responder três perguntas.",
   T("Não é desconto.<br>Não é sorte.",260,t=0,ate="Seu"), T("Seu perfil precisa<br><em>vender sem você.</em>",260,palavra="Seu"), N("3",520,palavra="três",tam=330), S("perguntas",900,palavra="perguntas")),
 cena("pista1","Primeira: isso é pra mim? Se a bio só diz o nome da loja, ela não sabe. Escreve pra quem você vende e o que resolve. Exemplo: moda confortável pra quem trabalha em pé o dia todo.",
   S("pergunta 1 de 3",250,t=0), T("<em>Isso é pra mim?</em>",340,palavra="isso"), C("Bio que não diz nada","“Loja Aurora ✨ Siga a gente!”",520,palavra="bio"),
   C("Bio que vende","“Moda confortável pra quem trabalha em pé o dia todo.”",830,True,palavra="Exemplo"), S("ela se reconheceu",1150,palavra="todo",mais=.2,som="ding")),
 cena("pista2","Segunda: quanto custa e como eu compro? Se ela precisa perguntar o preço, de madrugada ela desiste. Deixa o caminho pronto: valor, tamanho, entrega e o botão pra pedir.",
   S("pergunta 2 de 3",250,t=0), T("<em>Como eu compro?</em>",340,palavra="quanto"), C("Na legenda","“Preço no direct 😉”",520,palavra="precisa"), S("ela desistiu",790,palavra="desiste",som="erro"),
   L(["💰 Valor","📏 Tamanho","🛵 Entrega","👉 Pedir agora"],870,palavras=["valor","tamanho","entrega","botão"],palavra="valor",mais=-.3)),
 cena("pista3","Terceira: posso confiar? Essa quase todo mundo esquece. Mostra gente usando, resposta de cliente de verdade, o bastidor. Sem isso ela fecha o aplicativo e promete voltar depois. Spoiler: não volta.",
   S("pergunta 3 de 3",250,t=0), T("<em>Posso confiar?</em>",340,palavra="posso"), L(["📸 Gente usando","💬 Resposta de cliente","🎬 Bastidor"],540,palavras=["gente","resposta","bastidor"],palavra="Mostra"),
   T("“Depois eu volto.”",900,palavra="promete",tam=60), T("<em>Não volta.</em>",1010,palavra="Spoiler",som="erro")),
 cena("revela","Percebeu? Quem posta só pra aparecer depende de estar online. Quem responde essas três perguntas vende até dormindo. E acorda com pedido.",
   T("Postar pra aparecer<br>precisa de você.",260,palavra="Quem"), T("Responder as 3<br><em>vende dormindo.</em>",480,palavra="responde"), S("🔔 novo pedido",800,palavra="pedido",som="moeda"), K("pedido",800)),
 {"id":"cta","fala":"Abre o seu perfil agora e finge que são duas da manhã. Ele responde essas perguntas? Comenta madrugada que eu te mostro por onde começar.","fim":{"palavra":"madrugada","pergunta":"Seu perfil vende<br>enquanto você dorme?"}},
], "Tem alguém no seu perfil às 2h da manhã. 👀\n\nSeu perfil responde sozinho: isso é pra mim? como eu compro? posso confiar?\n\nComenta MADRUGADA.\n\n#marketingdigital #vendasonline #instagramparanegocios #empreendedorismo #conteudo")

V["duas-palavras"] = ("colunas", "Duas palavras estão enterrando suas vendas", [
 cena("gancho","Duas palavras estão enterrando as suas vendas. E aposto que você digitou as duas hoje.",
   T("Duas palavras<br>estão <em>enterrando</em><br>suas vendas.",250,t=0,som="impacto",ate="aposto"), T("E você digitou<br><em>hoje.</em>",260,palavra="aposto"), N("_ _ _  _ _ _",640,t=.8,tam=110,som="subida")),
 cena("misterio","Elas parecem educadas. Parecem até atendimento. Mas quando a cliente lê, ela some. Que palavras são essas?",
   S("parecem educadas",290,palavra="educadas"), S("parecem atendimento",390,palavra="atendimento"), S("a cliente some 👻",490,palavra="some",som="erro"), N("? ?",600,palavra="Que",tam=300,som="subida")),
 cena("virada","Chama inbox. É isso. Ela fez uma pergunta simples, e você mandou ela trabalhar.",
   N("“Chama<br>inbox”",340,t=0,tam=180), T("Ela perguntou.<br>Você <em>mandou ela<br>trabalhar.</em>",780,palavra="Ela",tam=68)),
 cena("pista1","Olha a diferença. Ela pergunta: quanto custa? Um responde: chama inbox. O outro responde: a calça sai por oitenta e nove, e tem do trinta e seis ao quarenta e oito. Qual é o seu?",
   S("diferença 1: o preço",250,t=0), C("Cliente","“Quanto custa?”",360,palavra="quanto",mais=-.2), C("Perde","“Chama inbox.”",600,palavra="Um",som="erro"),
   C("Vende","“R$ 89, do 36 ao 48. Qual é o seu?”",840,True,palavra="outro",som="ding")),
 cena("pista2","Ela diz: vou pensar. Um responde: tá bom, qualquer coisa chama. O outro pergunta: o que ficou em dúvida, o tamanho ou o valor? Quem pergunta descobre. Quem só concorda perde.",
   S("diferença 2: a dúvida",250,t=0), C("Cliente","“Vou pensar.”",360,palavra="pensar",mais=-.4), C("Perde","“Tá bom, qualquer coisa chama.”",600,palavra="Um",som="erro"),
   C("Vende","“O que ficou em dúvida: o tamanho ou o valor?”",840,True,palavra="outro",som="ding")),
 cena("pista3","E a terceira, que quase ninguém faz. A cliente some. Um esquece. O outro volta no dia seguinte e diz: separei o seu tamanho até hoje às seis. Quer que eu confirme? Simples, e com prazo de verdade.",
   S("diferença 3: o retorno",250,t=0), C("Perde","<i>nenhuma mensagem…</i>",420,palavra="esquece",mais=-.3,som="erro"), C("Vende","“Separei o seu tamanho até hoje às 18h. Quer que eu confirme?”",700,True,palavra="separei"),
   S("prazo de verdade, sem inventar",1100,palavra="prazo",som="ding"), K("confirme",900)),
 cena("revela","Percebeu? Atender é responder o que perguntaram. Vender é levar para o próximo passo. A diferença está numa frase a mais.",
   T("Atender é<br>responder.",270,palavra="Atender"), T("Vender é levar ao<br><em>próximo passo.</em>",500,palavra="Vender"), S("uma frase a mais",780,palavra="frase",som="moeda"), K("frase",800)),
 {"id":"cta","fala":"Abre a sua última conversa. Você atendeu ou vendeu? Comenta resposta que eu te mostro como virar essa chave.","fim":{"palavra":"resposta","pergunta":"Na sua última conversa,<br>você atendeu<br>ou vendeu?"}},
], "Duas palavras estão enterrando suas vendas: “chama inbox”. 🪦\n\nAtender é responder. Vender é levar para o próximo passo.\n\nComenta RESPOSTA.\n\n#vendas #atendimento #empreendedorismo #marketingdigital #negocios")

V["porta-trancada"] = ("porta", "Uma frase trancou a porta da sua loja", [
 cena("gancho","Alguém trancou a porta da sua loja. Tem gente do lado de fora querendo entrar. E quem trancou... foi você.",
   T("Alguém <em>trancou</em><br>a sua loja.",250,t=0,som="impacto",ate="quem"), T("E quem trancou<br><em>foi você.</em>",260,palavra="quem",som="impacto")),
 cena("misterio","A luz está acesa. O produto é bom. O preço é justo. Mesmo assim, ninguém passa dessa porta. Onde está a chave?",
   S("luz acesa",290,palavra="luz"), S("produto bom",390,palavra="produto"), S("preço justo",490,palavra="preço"), S("ninguém entra",590,palavra="ninguém",som="erro"), T("Onde está<br><em>a chave?</em>",700,palavra="Onde")),
 cena("virada","A porta é o seu posicionamento. É a primeira coisa que a pessoa tenta abrir. E tem três fechaduras.",
   T("A porta é o seu<br><em>posicionamento.</em>",270,palavra="porta"), N("🔒🔒🔒",620,palavra="três",tam=170,som="clique")),
 cena("pista1","Primeira fechadura: você vende pra todo mundo. Quando é pra todo mundo, ninguém sente que é com ele. Escolhe uma pessoa. Fala com ela como se estivesse na sua frente.",
   S("fechadura 1 de 3",250,t=0), T("“Vendo pra<br><em>todo mundo</em>”",350,palavra="vende"), C("Quem lê","“Não é comigo.”",680,palavra="ninguém",som="erro"), C("Sua chave","“Pra você que sai do trabalho sem tempo de cozinhar.”",960,True,palavra="Escolhe")),
 cena("pista2","Segunda fechadura: você fala do produto e esquece o problema. Ninguém acorda querendo uma marmita. Acorda querendo não se preocupar com o almoço. Vende o alívio.",
   S("fechadura 2 de 3",250,t=0), C("Fechado","“Marmitas 350g, várias opções.”",380,palavra="produto"), C("Aberto","“Seu almoço da semana resolvido no domingo.”",690,True,palavra="preocupar"), T("Venda o <em>alívio</em>.",1040,palavra="alívio",som="ding")),
 cena("pista3","Terceira, a mais traiçoeira: você copia o concorrente. Mesma frase, mesma foto, mesma promessa. Se tudo é igual, a pessoa escolhe pelo preço. E aí você trabalha mais pra ganhar menos.",
   S("fechadura 3 de 3",250,t=0), T("<em>Copiar</em> o vizinho",350,palavra="copia"), L(["Mesma frase","Mesma foto","Mesma promessa"],520,palavras=["frase","foto","promessa"],palavra="frase",mais=-.3),
   S("só sobra o preço",940,palavra="preço",som="erro"), T("Mais trabalho,<br><em>menos lucro.</em>",1040,palavra="trabalha",tam=64)),
 cena("revela","A chave é uma frase só: quem você ajuda, com o quê, e do seu jeito. Quando ela aparece, a porta abre. E quem estava lá fora, entra.",
   L(["Quem você ajuda","Com o quê","Do seu jeito"],380,titulo="🔑 A chave",palavras=["ajuda","quê","jeito"],palavra="chave",destaque=2), T("A porta <em>abre</em>.",900,palavra="abre",som="brilho"), K("entra",800)),
 {"id":"cta","fala":"Lê a sua bio agora. Ela abre a porta ou tranca? Comenta chave que eu te mostro como escrever a sua.","fim":{"palavra":"chave","pergunta":"A sua bio abre<br>a porta ou tranca?"}},
], "Alguém trancou a porta da sua loja. E foi você. 🔒\n\nA chave: quem você ajuda, com o quê e do seu jeito.\n\nComenta CHAVE.\n\n#posicionamento #marketingdigital #empreendedorismo #branding #negocios")

V["padaria-famosa"] = ("padaria", "A padaria que viralizou e vendeu menos pão", [
 cena("gancho","Imagina uma padaria que ficou famosa na internet. E na mesma semana, vendeu menos pão.",
   T("Ficou <em>famosa</em>.",250,t=0,som="ding",ate="vendeu"), N("1 MILHÃO",420,palavra="famosa",tam=150,ate="vendeu"), S("de visualizações",620,palavra="internet",ate="vendeu"), T("E vendeu<br><em>menos pão.</em>",280,palavra="vendeu",som="erro")),
 cena("misterio","Um milhão de pessoas viram o vídeo. Comentário, curtida, seguidor novo. E o balcão, vazio. Como isso acontece?",
   S("💬 comentários",290,palavra="Comentário"), S("❤️ curtidas",390,palavra="curtida"), S("👤 seguidores",490,palavra="seguidor"), S("balcão vazio",590,palavra="vazio",som="erro"), T("<em>Como?</em>",700,palavra="Como",som="subida",tam=120)),
 cena("virada","O vídeo era um gato dormindo em cima do pão. Todo mundo riu. Ninguém soube onde ficava a padaria.",
   N("🐈🍞",330,palavra="gato",tam=240,som="brilho"), T("Todo mundo <em>riu</em>.",700,palavra="riu"), T("Ninguém soube<br><em>onde era.</em>",850,palavra="Ninguém",som="erro")),
 cena("pista1","Erro um: alcançar qualquer pessoa. Gente do outro lado do país não vai comprar o seu pão. Antes de querer muitas visualizações, pergunta: elas moram perto?",
   S("erro 1 de 3",250,t=0), T("Alcance <em>errado</em>",350,palavra="alcançar"), C("Visualizações","“Amei! Pena que moro a 2 mil km.”",540,palavra="outro"), C("O que importa","“Sou do bairro. Que horas sai o pão?”",860,True,palavra="pergunta")),
 cena("pista2","Erro dois: divertir sem apresentar. O vídeo prendeu, mas não mostrou o nome, o bairro, nem o que vender. Humor é a isca. O negócio precisa aparecer junto.",
   S("erro 2 de 3",250,t=0), T("Divertiu e <em>sumiu</em>",350,palavra="divertir"), L(["✗ Nome","✗ Bairro","✗ O que vende"],520,palavras=["nome","bairro","vender"],palavra="nome",mais=-.3), T("Humor é a isca.<br><em>Mostre o negócio.</em>",960,palavra="Humor",tam=62,som="ding")),
 cena("pista3","Erro três, o pior de todos: não ter próximo passo. A pessoa riu, curtiu e passou para o outro vídeo. Faltou uma frase: fornada às cinco, guarda o seu pelo WhatsApp.",
   S("erro 3 de 3",250,t=0), T("Sem <em>próximo passo</em>",350,palavra="ter"), S("riu → curtiu → sumiu",560,palavra="passou",som="erro"), C("A frase que faltou","“Fornada às 17h. Guarda o seu pelo WhatsApp.”",760,True,palavra="fornada"), K("WhatsApp",900)),
 cena("revela","Percebeu? Viralizar é ser visto. Vender é ser lembrado pela pessoa certa, na hora de comprar. Melhor mil vizinhos do que um milhão de estranhos.",
   T("Viralizar é<br>ser visto.",270,palavra="Viralizar"), T("Vender é ser<br><em>lembrado.</em>",490,palavra="Vender"), T("1.000 vizinhos<br>&gt; <em>1 milhão</em><br>de estranhos",760,palavra="Melhor",som="impacto"), K("estranhos",800)),
 {"id":"cta","fala":"O seu conteúdo está chamando vizinho ou estranho? Comenta padaria que eu te mostro como atrair quem compra.","fim":{"palavra":"padaria","pergunta":"Você atrai quem ri<br>ou quem compra?"}},
], "A padaria que viralizou e vendeu menos pão. 🍞\n\nAlcance bom é o da pessoa certa, com um próximo passo.\n\nComenta PADARIA.\n\n#viral #alcance #marketinglocal #conteudo #empreendedorismo")


def inserir(slug, novas):
    cenas = V[slug][2]; i = next(k for k,c in enumerate(cenas) if c["id"]=="revela"); cenas[i:i] = novas
inserir("madrugada",[cena("pratica","E faz o teste hoje. Manda o seu perfil pra uma amiga que nunca comprou de você. Dá trinta segundos pra ela descobrir o que você vende, quanto custa e como pede. Se ela travar, a cliente da madrugada também trava.",
  S("faça o teste hoje",260,palavra="teste"), N("30s",360,palavra="trinta",tam=260,som="subida"), L(["O que você vende?","Quanto custa?","Como eu peço?"],720,palavras=["vende","custa","pede"],palavra="vende",mais=-.3), T("Travou? <em>Ela também.</em>",1150,palavra="travar",tam=58,som="erro"))])
inserir("duas-palavras",[cena("pratica","Quer um jeito fácil de não errar mais? Toda resposta sua precisa de três pedaços: responde o que foi perguntado, entrega um detalhe que ajuda a decidir e termina com uma pergunta. Responde, ajuda, pergunta. Só isso.",
  S("a fórmula",260,palavra="jeito"), T("Toda resposta tem<br><em>3 pedaços</em>",360,palavra="Toda"), L(["1. Responde","2. Ajuda a decidir","3. Pergunta"],640,palavras=["responde","entrega","termina"],palavra="responde",mais=-.3), T("Só <em>isso</em>.",1080,palavra="Só",som="ding"))])
inserir("porta-trancada",[cena("pratica","Quer ver na prática? Em vez de: doces artesanais, faça sua encomenda. Tenta assim: bolo de festa pra mãe sem tempo, encomendado em cinco minutos. A segunda diz pra quem é, o que resolve e por que é fácil. Uma pede a encomenda. A outra já mostra a festa pronta.",
  S("na prática",260,palavra="prática"), C("Tranca","“Doces artesanais. Faça sua encomenda.”",360,palavra="doces",mais=-.3,som="erro"), C("Abre","“Bolo de festa pra mãe sem tempo. Encomende em 5 minutos.”",650,True,palavra="bolo"),
  L(["Pra quem é","O que resolve","Por que é fácil"],1010,palavras=["quem","resolve","fácil"],palavra="quem",mais=-.2))])
inserir("padaria-famosa",[cena("pratica","Agora imagina o mesmo gato, com um ajuste. Na tela: Padaria Lume, ao lado da praça. No fim: ele só acorda quando sai o pão das cinco, vem buscar o seu. A graça é a mesma. Só que agora quem riu sabe quem é você, onde fica e a que horas passar. A fila é outra.",
  S("o mesmo vídeo, com ajuste",260,palavra="ajuste"), N("🐈🍞",340,palavra="gato",tam=170), C("Na tela","“📍 Padaria Lume, ao lado da praça”",600,True,palavra="Padaria"), C("No final","“Ele só acorda no pão das 17h. Vem buscar!”",880,True,palavra="fim"),
  T("A fila é <em>outra</em>.",1180,palavra="fila",som="moeda",tam=60), K("fila",1100))])

# posições conferidas nos quadros, para nenhum cartão cobrir outro
def mover(slug, id, tops):
    c = next(x for x in V[slug][2] if x["id"]==id)
    itens = [v for v in c["visual"] if v["tipo"]!="confete"]
    for v, t in zip(itens, tops):
        if t is not None: v["top"] = t
def cartao(slug, id, comeco, nome, texto, top):
    c = next(x for x in V[slug][2] if x["id"]==id)
    k = next(i for i,v in enumerate(c["visual"]) if v.get("texto","").startswith(comeco))
    v = c["visual"][k]; c["visual"][k] = {**C(nome, texto, top, True), **{a: v[a] for a in ("palavra","som") if a in v}}
mover("duas-palavras","pista1",[250,340,650,970]); mover("duas-palavras","pista2",[250,340,650,990])
mover("madrugada","pista1",[250,340,520,890,1200]); mover("madrugada","pista3",[250,340,520,1050,1160]); mover("madrugada","pratica",[260,330,700,1200])
mover("porta-trancada","pista3",[250,350,500,960,1060]); mover("porta-trancada","pratica",[250,330,640,1040])
mover("padaria-famosa","virada",[300,620,760])
cartao("padaria-famosa","pista2","Humor","A regra","Humor é a isca. Mostre o negócio.",960)
cartao("padaria-famosa","revela","1.000","O que vale mais","1.000 vizinhos, e não 1 milhão de estranhos.",780)
mover("padaria-famosa","pratica",[260,330,560,850,1220])

raiz = pathlib.Path(__file__).parent
for slug, (mundo, titulo, cenas, legenda) in V.items():
    d = raiz / slug; d.mkdir(exist_ok=True)
    (d/"roteiro.json").write_text(json.dumps({"titulo":titulo,"arroba":"@flamme_mkt","mundo":mundo,"velocidade":1.50,"legenda":legenda,"cenas":cenas}, ensure_ascii=False, indent=1))
    print(slug, sum(len(c["fala"].split()) for c in cenas), "palavras")
