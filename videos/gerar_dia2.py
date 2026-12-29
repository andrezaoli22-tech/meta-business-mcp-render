# Lote de 29/12
import json, pathlib
def I(tipo, texto, top, **k): return {"tipo":tipo,"texto":texto,"top":top,**k}
def T(x, top=260, **k): return I("titulo",x,top,**k)
def S(x, top=250, **k): return I("selo",x,top,**k)
def N(x, top, **k): return I("numero",x,top,**k)
def C(nome, x, top, nosso=False, **k): return {**I("card",x,top,**k),"nome":nome,"nosso":nosso}
def L(linhas, top, **k): return {"tipo":"lista","linhas":linhas,"top":top,**k}
def K(p, top=800): return {"tipo":"confete","palavra":p,"top":top}
def c(i, fala, *v): return {"id":i,"fala":fala,"visual":list(v)}
def cta(fala, palavra, pergunta): return {"id":"cta","fala":fala,"fim":{"palavra":palavra,"pergunta":pergunta}}
V = {}
V["seguidor-fantasma"] = ("plateia","O seguidor que nunca curtiu nada vai comprar de você",[
 c("gancho","Tem uma pessoa te assistindo agora. Ela nunca curtiu nada seu. E talvez seja ela quem vai comprar.",
   T("Tem alguém<br><em>te assistindo.</em>",250,t=0,som="impacto",ate="Ela"), T("Nunca curtiu<br><em>nada seu.</em>",260,palavra="Ela",ate="talvez"), T("E é ela quem<br><em>vai comprar.</em>",260,palavra="talvez",som="moeda")),
 c("misterio","Ela não comenta. Não manda coração. Não aparece em nenhuma notificação. Para você, ela nem existe. Então como descobrir que ela está ali?",
   S("não comenta",290,palavra="comenta"), S("não manda coração",390,palavra="coração"), S("não aparece",490,palavra="aparece"), T("Como saber que<br><em>ela está ali?</em>",620,palavra="Então")),
 c("virada","Pare de olhar só curtida. Quem vai comprar costuma agir em silêncio. E deixa três pistas.",
   T("Pare de olhar<br>só <em>curtida.</em>",260,palavra="Pare"), N("3",520,palavra="três",tam=300), S("pistas",880,palavra="pistas")),
 c("pista1","Primeira pista: o salvamento. Quem salva um post quer voltar nele. Geralmente é preço, lista, passo a passo, antes e depois. Se o seu conteúdo não dá motivo pra guardar, essa pessoa só passa.",
   S("pista 1 de 3",250,t=0), T("Ela <em>salva</em>.",340,palavra="salvamento"), L(["💰 Preço","📋 Lista","👣 Passo a passo","🔁 Antes e depois"],530,palavras=["preço","lista","passo","antes"],palavra="preço",mais=-.3), T("Dê motivo pra guardar.",1140,palavra="guardar",tam=54)),
 c("pista2","Segunda pista: o envio. Ela manda pra uma amiga e escreve, olha isso aqui. Ninguém vê, mas é o elogio mais forte que existe. Faça conteúdo que a pessoa tenha vontade de mandar pra alguém específico.",
   S("pista 2 de 3",250,t=0), T("Ela <em>envia</em>.",340,palavra="envio"), C("Ela, pra uma amiga","“Olha isso aqui, é a sua cara!”",540,palavra="manda"), C("Seu próximo post","“Manda pra quem sempre pergunta o que dar de presente.”",870,True,palavra="Faça")),
 c("pista3","Terceira pista: a visita ao perfil. Ela entra, lê a bio, olha os três primeiros posts e decide. Sem dizer uma palavra. Se ali não estiver claro o que você vende e como comprar, ela sai do mesmo jeito que entrou.",
   S("pista 3 de 3",250,t=0), T("Ela <em>visita</em>.",340,palavra="visita"), L(["Lê a bio","Olha 3 posts","Decide"],540,palavras=["bio","posts","decide"],palavra="bio",mais=-.3), T("Ficou claro o que<br>você vende?",980,palavra="claro",tam=60)),
 c("pratica","Faz assim hoje: abre as estatísticas dos seus últimos posts e olha salvamentos, envios e visitas ao perfil. O post que ganhou nisso é o que merece uma segunda versão, mesmo que tenha poucas curtidas.",
   S("faça hoje",250,palavra="hoje"), T("Abra as<br><em>estatísticas</em>",340,palavra="estatísticas"), L(["🔖 Salvamentos","📤 Envios","👤 Visitas ao perfil"],640,palavras=["salvamentos","envios","visitas"],palavra="salvamentos",mais=-.3), T("Faça a <em>versão 2</em>.",1100,palavra="versão",som="ding",tam=64)),
 c("revela","Percebeu? Curtida é aplauso. Silêncio pode ser interesse. Quem cria só pra ser aplaudido esquece de quem está quase comprando.",
   T("Curtida é <em>aplauso</em>.",280,palavra="Curtida"), T("Silêncio pode ser<br><em>interesse</em>.",430,palavra="Silêncio"), K("comprando")),
 cta("Olha o seu último post. Você falou com quem aplaude ou com quem compra? Comenta silêncio que eu te mostro como ler essas pistas.","silêncio","Você escuta quem<br>não curte?")],
 "Ela nunca curtiu nada seu. E pode ser quem vai comprar. 👀\n\nOlhe salvamentos, envios e visitas ao perfil.\n\nComenta SILÊNCIO.\n\n#engajamento #instagramparanegocios #marketingdigital #vendasonline #conteudo")

V["outra-lingua"] = ("idiomas","Sua cliente não fala a sua língua",[
 c("gancho","A sua cliente não entende uma palavra do que você diz. E ela fala português, igual a você.",
   T("Sua cliente não<br><em>entende você.</em>",250,t=0,som="impacto",ate="ela"), T("E ela fala<br><em>português.</em>",260,palavra="ela",som="pop")),
 c("misterio","Você explica, capricha, posta. Ela lê, não sente nada e vai embora. Que língua é essa que só você fala?",
   S("você explica",290,palavra="explica"), S("você capricha",390,palavra="capricha"), S("ela vai embora",490,palavra="embora",som="erro"), T("Que língua<br><em>é essa?</em>",620,palavra="Que")),
 c("virada","É o idioma do especialista. Ele parece profissional, mas afasta. E tem três sotaques.",
   T("O idioma do<br><em>especialista.</em>",270,palavra="idioma"), N("3",540,palavra="três",tam=300), S("sotaques",900,palavra="sotaques")),
 c("pista1","O primeiro é o nome técnico. Você diz: hidratação com reposição lipídica. Ela pensa: isso resolve o meu cabelo armado? Comece pela dor do jeito que ela conta. O nome bonito vem depois.",
   S("sotaque 1 de 3",250,t=0), T("Nome <em>técnico</em>",340,palavra="técnico"), C("Você diz","“Hidratação com reposição lipídica.”",530,palavra="diz"), C("Ela entende","“Seu cabelo arma quando chove? A gente resolve.”",870,True,palavra="Comece"), S("o nome bonito vem depois",1200,palavra="depois")),
 c("pista2","O segundo é a palavra vazia. Qualidade, excelência, soluções, experiência única. Todo mundo escreve e ninguém enxerga nada. Troque por uma cena: chega quente, em quarenta minutos, na sua porta.",
   S("sotaque 2 de 3",250,t=0), T("Palavra <em>vazia</em>",340,palavra="vazia"), L(["Qualidade","Excelência","Soluções","Experiência única"],520,palavras=["Qualidade","excelência","soluções","experiência"],palavra="Qualidade",mais=-.3), C("Troque por uma cena","“Chega quente, em 40 minutos, na sua porta.”",1080,True,palavra="cena")),
 c("pista3","O terceiro é falar de você. Nós somos, nós temos, nós fazemos há anos. Ela quer saber o que muda na vida dela. Comece a frase com você e veja a diferença na hora.",
   S("sotaque 3 de 3",250,t=0), T("Só fala de <em>si</em>",340,palavra="falar"), C("Sobre você","“Nós temos agenda online.”",530,palavra="temos"), C("Sobre ela","“Você marca seu horário sem precisar ligar.”",870,True,palavra="Comece")),
 c("pratica","Quer o dicionário dela? Está nas mensagens que você já recebeu. Copia as frases exatas das clientes, com as mesmas palavras. A legenda mais forte que você vai escrever já foi escrita por uma delas.",
   S("o dicionário dela",250,palavra="dicionário"), T("Está nas suas<br><em>mensagens.</em>",340,palavra="mensagens"), C("Cliente","“Não aguento mais unha que descasca em dois dias.”",620,palavra="frases"), C("Sua legenda","“Sua unha descasca em dois dias?”",960,True,palavra="legenda")),
 c("revela","Percebeu? Falar difícil mostra o que você sabe. Falar a língua dela mostra que você entendeu. E gente compra de quem entende.",
   T("Falar difícil<br>mostra o que <em>sabe</em>.",270,palavra="difícil"), T("Falar a língua dela<br>mostra que <em>entendeu</em>.",500,palavra="língua"), K("entende")),
 cta("Lê a sua última legenda em voz alta. Uma cliente falaria assim? Comenta traduz que eu te mostro como reescrever.","traduz","Sua legenda precisa<br>de tradutor?")],
 "Sua cliente fala português. E mesmo assim não entende você. 🗣️\n\nTroque nome técnico, palavra vazia e “nós” por uma cena da vida dela.\n\nComenta TRADUZ.\n\n#copywriting #marketingdigital #comunicacao #empreendedorismo #conteudo")

V["video-escondido"] = ("lupa","Tem um mês de conteúdo escondido no seu celular",[
 c("gancho","Tem um mês de vídeos escondido no seu celular. Não é na galeria. E você apaga um pouco dele todo dia.",
   T("Um mês de vídeos<br><em>escondido.</em>",250,t=0,som="impacto",ate="Não"), T("No seu celular.<br><em>Não na galeria.</em>",260,palavra="Não",ate="apaga"), T("E você <em>apaga</em><br>todo dia.",260,palavra="apaga",som="erro")),
 c("misterio","Enquanto isso você senta, olha a tela em branco e pensa: eu não tenho o que postar. Onde está esse conteúdo todo?",
   N("...",380,palavra="branco",tam=260), T("“Não tenho o<br>que <em>postar</em>.”",300,palavra="pensa"), T("<em>Onde está?</em>",760,palavra="Onde",som="subida")),
 c("virada","Nas conversas com seus clientes. Cada pergunta ali é um vídeo pronto. E existem três tipos que valem ouro.",
   T("Nas suas<br><em>conversas.</em>",270,t=0,som="brilho"), N("3",540,palavra="três",tam=300), S("tipos que valem ouro",900,palavra="tipos")),
 c("pista1","O primeiro: a pergunta repetida. Entrega no meu bairro? Aceita cartão? Demora quanto? Se três pessoas perguntaram, muitas outras pensaram e ficaram quietas. Responda em vídeo, uma por vez.",
   S("tipo 1: a repetida",250,t=0), C("Cliente","“Entrega no meu bairro?”",340,palavra="Entrega"), C("Cliente","“Aceita cartão?”",650,palavra="Aceita"), C("Cliente","“Demora quanto?”",960,palavra="Demora"), S("um vídeo pra cada",1240,palavra="Responda",som="ding")),
 c("pista2","O segundo: o medo. Será que serve em mim? E se estragar? Essa frase mostra o que está travando a compra. Grave mostrando a troca, a prova, o cuidado. Medo respondido vira pedido.",
   S("tipo 2: o medo",250,t=0), C("Cliente","“Será que serve em mim?”",340,palavra="Será"), C("Cliente","“E se estragar?”",650,palavra="estragar",mais=-.3), L(["Mostre a troca","Mostre a prova","Mostre o cuidado"],970,palavras=["troca","prova","cuidado"],palavra="troca",mais=-.3)),
 c("pista3","O terceiro: a comemoração. Ficou lindo, minha mãe amou. Peça pra mostrar, sem inventar nada. Uma frase de cliente de verdade convence mais do que dez legendas suas.",
   S("tipo 3: a comemoração",250,t=0), C("Cliente","“Ficou lindo, minha mãe amou!”",360,palavra="Ficou"), T("Peça permissão<br>pra <em>mostrar</em>.",700,palavra="Peça"), T("Real, <em>sem inventar</em>.",920,palavra="inventar",tam=60), K("verdade",700)),
 c("pratica","Faz agora: abre suas últimas vinte conversas e anota cada pergunta numa lista. Pronto, seu calendário está feito. Sem inspiração, sem tela em branco, só respondendo quem já quer comprar.",
   S("faça agora",250,palavra="agora"), N("20",340,palavra="vinte",tam=260), S("últimas conversas",640,palavra="conversas"), L(["Seg: entrega","Ter: tamanho","Qua: pagamento"],740,palavras=["pergunta","lista","calendário"],palavra="pergunta",mais=-.3), T("Calendário <em>pronto</em>.",1180,palavra="feito",som="ding",tam=60)),
 c("revela","Percebeu? Quem espera inspiração posta quando dá. Quem escuta o cliente nunca fica sem assunto.",
   T("Esperar inspiração:<br>posta <em>quando dá</em>.",280,palavra="inspiração"), T("Escutar o cliente:<br><em>nunca falta assunto</em>.",520,palavra="escuta",tam=60), K("assunto")),
 cta("Qual foi a última pergunta que te fizeram? Ela é o seu próximo vídeo. Comenta pergunta que eu te ajudo a transformar em roteiro.","pergunta","Qual foi a última<br>que te fizeram?")],
 "Tem um mês de vídeos escondido no seu celular. 🔎\n\nEstá nas conversas: a pergunta repetida, o medo e a comemoração.\n\nComenta PERGUNTA.\n\n#criacaodeconteudo #ideiasdeconteudo #marketingdigital #empreendedorismo #instagram")

V["morreu-no-oi"] = ("feed","Seu vídeo morre antes de você dizer oi",[
 c("gancho","O seu vídeo morreu antes de você dizer oi. E o culpado foi justamente o oi.",
   T("Seu vídeo <em>morreu</em><br>antes do “oi”.",250,t=0,som="impacto",ate="culpado"), T("O culpado?<br><em>O próprio “oi”.</em>",260,palavra="culpado",som="erro")),
 c("misterio","Oi gente, tudo bem, hoje eu vim falar. Enquanto você cumprimenta, o dedo já subiu. O que precisa estar no lugar disso?",
   C("Começo do vídeo","“Oi gente, tudo bem? Hoje eu vim falar…”",300,t=0), S("o dedo já subiu 👆",680,palavra="dedo",som="erro"), T("O que vai<br><em>no lugar?</em>",820,palavra="que")),
 c("virada","Uma dúvida. A pessoa só fica quando precisa saber o final. E você tem três jeitos de criar isso.",
   T("No lugar vai uma<br><em>dúvida.</em>",270,palavra="dúvida"), N("3",540,palavra="três",tam=300), S("jeitos",900,palavra="jeitos")),
 c("pista1","Primeiro jeito: a contradição. Junte duas coisas que não combinam. Exemplo: a confeiteira que vendeu mais bolo quando parou de mostrar bolo. A cabeça não aceita e fica pra entender.",
   S("jeito 1 de 3",250,t=0), T("A <em>contradição</em>",340,palavra="contradição"), C("Exemplo de gancho","“Ela vendeu mais bolo quando parou de mostrar bolo.”",560,True,palavra="confeiteira"), T("A cabeça quer<br><em>entender</em>.",940,palavra="entender",tam=64)),
 c("pista2","Segundo jeito: o erro escondido. Diga que a pessoa está fazendo algo errado sem contar o quê. Exemplo: você está lavando o tênis branco do jeito que amarela. Quem tem tênis branco não sai.",
   S("jeito 2 de 3",250,t=0), T("O erro <em>escondido</em>",340,palavra="erro"), C("Exemplo de gancho","“Você lava seu tênis branco do jeito que amarela.”",560,True,palavra="lavando"), T("Quem tem, <em>fica</em>.",940,palavra="sai",tam=64)),
 c("pista3","Terceiro jeito: começar pelo meio. Sem apresentação, sem introdução. A primeira imagem já é a coisa acontecendo. O bolo caindo, a mancha saindo, a cliente abrindo a caixa. A explicação vem depois, quando ela já decidiu ficar.",
   S("jeito 3 de 3",250,t=0), T("Comece pelo <em>meio</em>",340,palavra="começar"), L(["🎂 O bolo caindo","🧽 A mancha saindo","📦 A caixa abrindo"],540,palavras=["bolo","mancha","caixa"],palavra="bolo",mais=-.3), T("Explique <em>depois</em>.",1020,palavra="depois",tam=64)),
 c("pratica","Só uma regra pra não virar enganação: o que o começo promete, o final tem que entregar. Se prometeu um erro, mostre o erro e o conserto. Senão a pessoa fica uma vez e nunca mais.",
   S("uma regra",250,palavra="regra"), T("Prometeu?<br><em>Entregue.</em>",340,palavra="promete"), L(["Mostre o erro","Mostre o conserto"],640,palavras=["erro","conserto"],palavra="erro",n=0,mais=-.2), T("Sem isso,<br>ela <em>não volta</em>.",980,palavra="nunca",tam=64)),
 c("revela","Percebeu? Cumprimento é educação. Gancho é convite. Primeiro prenda, depois se apresente. Quem ficou até o fim quer saber quem você é.",
   T("Primeiro <em>prenda</em>.",300,palavra="Primeiro"), T("Depois se<br><em>apresente</em>.",460,palavra="depois"), K("fim")),
 cta("Qual é a primeira frase do seu último vídeo? Comenta gancho que eu te ajudo a reescrever.","gancho","Seu vídeo começa<br>com “oi”?")],
 "Seu vídeo morreu antes de você dizer oi. 💀\n\nContradição, erro escondido ou começar pelo meio. E sempre entregue o que prometeu.\n\nComenta GANCHO.\n\n#reels #gancho #criacaodeconteudo #alcance #marketingdigital")

V["fila-antes-de-abrir"] = ("obra","A loja que tinha fila antes de abrir",[
 c("gancho","Imagina uma loja com fila na porta. Ela ainda não abriu. Não tem produto na prateleira. E já está vendendo.",
   T("Loja com <em>fila</em>.",260,t=0,som="impacto",ate="ainda"), T("Que ainda<br><em>não abriu.</em>",260,palavra="ainda",ate="vendendo"), T("E já está<br><em>vendendo.</em>",260,palavra="vendendo",mais=-.3,som="moeda")),
 c("misterio","Sem inauguração, sem vitrine, sem placa. Enquanto muita gente gasta tudo pra abrir e depois torce pra alguém aparecer. O que essa loja fez antes?",
   S("sem inauguração",290,palavra="inauguração"), S("sem vitrine",390,palavra="vitrine"), S("sem placa",490,palavra="placa"), T("O que ela fez<br><em>antes?</em>",620,palavra="que")),
 c("virada","Ela juntou gente antes de gastar. Três passos, feitos só com um celular.",
   T("Juntou gente<br>antes de <em>gastar</em>.",270,palavra="juntou"), N("3",540,palavra="Três",tam=300), S("passos com o celular",900,palavra="passos")),
 c("pista1","Passo um: conta o bastidor. Mostra a ideia, o teste, até o que deu errado. Quem acompanha o começo sente que faz parte. E quem faz parte quer ver a porta abrir.",
   S("passo 1 de 3",250,t=0), T("Mostre o <em>bastidor</em>",340,palavra="bastidor"), L(["💡 A ideia","🧪 O teste","🙈 O que deu errado"],540,palavras=["ideia","teste","errado"],palavra="ideia",mais=-.3), T("Quem acompanha<br><em>faz parte</em>.",1020,palavra="parte",tam=64)),
 c("pista2","Passo dois: deixa as pessoas escolherem. Qual sabor primeiro? Qual cor? Qual horário? Elas respondem, você aprende o que vender e ninguém precisa adivinhar estoque.",
   S("passo 2 de 3",250,t=0), T("Deixe <em>escolherem</em>",340,palavra="escolherem"), C("Enquete","“Qual sabor entra primeiro?”",530,True,palavra="sabor"), C("Enquete","“Sábado de manhã ou sexta à noite?”",860,True,palavra="horário"), T("Sem <em>adivinhar</em>.",1200,palavra="adivinhar",tam=60)),
 c("pista3","Passo três: abre uma lista de espera de verdade. Quem quiser o primeiro lote deixa o nome. Se ninguém deixar, melhor descobrir agora, antes do aluguel. Se deixarem, você já abre com pedido.",
   S("passo 3 de 3",250,t=0), T("Lista de <em>espera</em>",340,palavra="lista"), L(["Ana · 1 caixa","Bruno · 2 caixas","Carla · 1 caixa"],540,titulo="Primeiro lote (exemplo)",palavras=["lote","deixa","nome"],palavra="lote",mais=-.3), T("Ninguém? Descubra<br><em>antes do aluguel</em>.",1040,palavra="ninguém",tam=56)),
 c("pratica","E se você já tem negócio aberto? Funciona igual. Antes de lançar um produto novo, mostra o teste, pede opinião e abre a lista. Você lança pra quem já está esperando, e não pra uma sala vazia.",
   S("já está aberto?",250,palavra="aberto"), T("Funciona<br><em>igual.</em>",340,palavra="igual"), L(["Mostre o teste","Peça opinião","Abra a lista"],640,palavras=["teste","opinião","lista"],palavra="teste",mais=-.3), T("Lance pra quem<br><em>já espera</em>.",1100,palavra="esperando",tam=60)),
 c("revela","Percebeu? Abrir a porta e esperar é aposta. Juntar gente antes é começo. O negócio nasce na conversa, não na inauguração.",
   T("Abrir e esperar<br>é <em>aposta</em>.",270,palavra="Abrir"), T("Juntar antes<br>é <em>começo</em>.",500,palavra="Juntar"), K("inauguração")),
 cta("O que você quer abrir ou lançar? Comenta lista que eu te mostro como começar a juntar gente.","lista","Vai esperar abrir<br>pra ter cliente?")],
 "A loja ainda não abriu e já tinha fila. 🚪\n\nBastidor, escolha do público e lista de espera: junte gente antes de gastar.\n\nComenta LISTA.\n\n#empreendedorismo #negocioproprio #lancamento #marketingdigital #vendas")

# posições conferidas nos quadros
def mover(slug, cid, tops):
    x = next(y for y in V[slug][2] if y["id"]==cid)
    for v,t in zip([v for v in x["visual"] if v["tipo"]!="confete"], tops):
        if t is not None: v["top"] = t
mover("outra-lingua","pista1",[250,340,530,870,1270])
mover("outra-lingua","pratica",[250,340,620,1020])
mover("video-escondido","pista1",[250,340,690,1010,1310])
mover("video-escondido","pista2",[250,340,690,1010])
mover("morreu-no-oi","pista1",[250,340,560,1010])
mover("morreu-no-oi","pista2",[250,340,560,1010])

raiz = pathlib.Path(__file__).parent
for slug,(mundo,titulo,cenas,legenda) in V.items():
    d = raiz/slug; d.mkdir(exist_ok=True)
    (d/"roteiro.json").write_text(json.dumps({"titulo":titulo,"arroba":"@flamme_mkt","mundo":mundo,"velocidade":1.50,"legenda":legenda,"cenas":cenas},ensure_ascii=False,indent=1))
    print(slug, sum(len(x["fala"].split()) for x in cenas))
