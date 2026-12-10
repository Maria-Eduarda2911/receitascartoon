# Dados do catálogo. Mantemos apenas receitas que aparecem de fato
# nos desenhos. As imagens são prints dos episódios (veja CENAS no final).

DESENHOS = [
    ("A Princesa e o Sapo", "", "#3A9D5D"),
    ("Bob Esponja", "", "#f2b705"),
    ("Garfield", "", "#F97316"),
    ("Hora de Aventura", "", "#2bb3c0"),
    ("Naruto", "", "#ff7a00"),
    ("Os Simpsons", "", "#3aa0e8"),
    ("Pica-Pau", "", "#E63946"),
    ("Pucca", "", "#E11D48"),
    ("Ratatouille", "", "#D94E34"),
    ("Scooby-Doo", "", "#14B8A6"),
    ("Steven Universo", "", "#FF6B8B"),
]

# (desenho, titulo, descricao, tempo_min, porcoes, dificuldade, ingredientes, preparo)
RECEITAS = [
    ("A Princesa e o Sapo", "Bolinhos da Tiana",
     "Os bolinhos fofinhos de Nova Orleans polvilhados com muito açúcar de confeiteiro e regados com mel que conquistam toda a cidade.",
     90, 12, "Médio",
     """2 e 1/2 xícaras de farinha de trigo
1/2 xícara de leite morno
1/4 de xícara de açúcar
1 envelope de fermento biológico seco (10 g)
1 ovo batido
2 colheres de sopa de manteiga derretida
1 pitada de sal
Óleo vegetal para fritar
1/2 xícara de açúcar de confeiteiro para polvilhar
Mel a gosto para finalizar""",
     """Dissolva o fermento e o açúcar no leite morno e deixe descansar por 5 minutos até espumar.
Misture o ovo, a manteiga derretida e o sal e vá adicionando a farinha de trigo aos poucos até formar uma massa macia.
Sove a massa por 5 minutos, coloque em uma tigela untada, cubra e deixe crescer por 1 hora até dobrar de volume.
Abra a massa em uma superfície enfarinhada com cerca de 1 cm de espessura e corte em quadrados médios.
Frite em óleo quente (180 °C) por cerca de 1 a 2 minutos de cada lado até inflarem e ficarem dourados.
Escorra em papel absorvente, polvilhe bastante açúcar de confeiteiro por cima e sirva com um fio de mel."""),

    ("Bob Esponja", "Hambúrguer de Siri",
     "O lendário sanduíche secreto do Siri Cascudo que conquistou toda a Fenda do Biquíni, montado na ordem exata ensinada pelo Bob Esponja.",
     25, 2, "Fácil",
     """2 pães de hambúrguer com gergelim
2 hambúrgueres de carne ou siri temperados (150 g cada)
2 fatias de queijo cheddar
4 folhas frescas de alface americana
4 rodelas de tomate maduro
4 rodelas de cebola roxa
6 fatias de picles de pepino
2 colheres de sopa de ketchup
2 colheres de sopa de mostarda amarela
1 colher de chá de sal
1/2 colher de chá de pimenta-do-reino""",
     """Tempere os hambúrgueres com sal e pimenta-do-reino e grelhe em frigideira ou chapa quente por cerca de 4 minutos de cada lado.
Nos últimos instantes na chapa, coloque uma fatia de queijo cheddar sobre cada hambúrguer e tampe por 1 minuto para derreter bem.
Corte os pães ao meio e sele rapidamente a parte interna na frigideira até dourar levemente.
Monte seguindo a ordem oficial do Bob Esponja: base do pão, hambúrguer com queijo derretido, alface, tomate, cebola, picles, ketchup e mostarda.
Finalize fechando com a tampa do pão com gergelim e sirva imediatamente."""),

    ("Garfield", "Lasanha do Garfield",
     "A clássica lasanha à bolonhesa com camadas generosas de molho encorpado, presunto, queijo derretido e muito parmesão que faz qualquer segunda-feira valer a pena.",
     70, 6, "Médio",
     """500 g de massa pré-cozida para lasanha
500 g de carne moída (patinho ou acém)
1 cebola média picada
3 dentes de alho picados
2 latas de tomate pelado ou 700 g de molho de tomate rústico
2 colheres de sopa de extrato de tomate
2 colheres de sopa de azeite de oliva
300 g de queijo muçarela fatiado
200 g de presunto fatiado
150 g de queijo ricota esfarelado (ou requeijão cremoso)
100 g de queijo parmesão ralado na hora
Folhas de manjericão fresco e orégano a gosto
Sal e pimenta-do-reino a gosto""",
     """Aqueça o azeite em uma panela grande e refogue a cebola e o alho até dourarem levemente.
Acrescente a carne moída, tempere com sal, pimenta-do-reino e orégano, e refogue até ficar bem soltinha e dourada.
Junte o extrato de tomate, o molho de tomate e as folhas de manjericão, deixe cozinhar em fogo baixo por 15 minutos até encorpar e reserve.
Em um refratário grande, espalhe uma camada fina de molho no fundo e intercale camadas de massa para lasanha, molho à bolonhesa, presunto, ricota e muçarela.
Repita as camadas até terminar os ingredientes, finalizando com bastante molho, muçarela e o queijo parmesão ralado por cima.
Cubra com papel-alumínio e leve ao forno preaquecido a 200 °C por 30 minutos.
Retire o papel-alumínio e deixe assar por mais 10 a 15 minutos até gratinar e borbulhar nas bordas antes de servir."""),

    ("Hora de Aventura", "Panqueca de Bacon",
     "A panqueca hot da dupla Finn e Jake com bacon na frigideira, como aparece no episódio em forma de cena icônica.",
     25, 3, "Fácil",
     """1 xícara de farinha de trigo
1 colher (sopa) de fermento
1 colher (sopa) de açúcar
1 ovo
3/4 xícara de leite
6 fatias de bacon
Mel ou xarope de bordo""",
     """Misture a farinha, o fermento, o açúcar, o ovo e o leite.
Frite o bacon por 2 minutos em frigideira antiaderente, sem deixar crocante.
Despeje a massa por cima do bacon na própria frigideira.
Vire quando surgirem bolhas e doure o outro lado.
Sirva com mel."""),

    ("Naruto", "Ramen Ichiraku Caseiro",
     "A tigela enorme de ramen com ovos, massa e legumes que aparece na cena clássica do Naruto.",
     35, 2, "Médio",
     """200 g de macarrão para lámen
1 litro de caldo de frango
2 colheres (sopa) de shoyu
1 colher (chá) de óleo de gergelim
2 ovos cozidos
Fatias de frango ou porco cozido
Cebolinha e nori""",
     """Aqueça o caldo com o shoyu e o óleo de gergelim.
Cozinhe o macarrão em outra panela, conforme a embalagem, e escorra.
Divida o macarrão em duas tigelas e cubra com o caldo quente.
Finalize com ovo cortado ao meio, carne, cebolinha e nori."""),

    ("Os Simpsons", "Donut Rosa do Homer",
     "A rosquinha rosa com glacê que Homer segura com a expressão de quem já sabe que é a melhor coisa da cozinha.",
     40, 8, "Médio",
     """2 xícaras de farinha de trigo
1/2 xícara de açúcar
1 colher (sopa) de fermento
1/2 xícara de leite
2 ovos
1/4 xícara de óleo
1 colher (chá) de baunilha
Cobertura: 1 xícara de açúcar de confeiteiro, 2 colheres (sopa) de leite e corante rosa
Granulado colorido""",
     """Preaqueça o forno a 180 °C.
Misture todos os ingredientes da massa até ficar homogênea.
Coloque em forma de donut untada e asse por 12 a 15 minutos.
Misture o açúcar de confeiteiro, o leite e o corante para fazer a cobertura.
Mergulhe os donuts frios na cobertura e finalize com granulado."""),

    ("Os Simpsons", "Hambúrguer do Krusty",
     "O gigantesco e exagerado hambúrguer do Krusty Burger com queijo derretido, molho especial cremoso e pão com gergelim.",
     25, 4, "Fácil",
     """500 g de carne moída (cerca de 80% carne / 20% gordura)
1 colher de chá de sal
1/2 colher de chá de pimenta-do-reino
4 fatias de queijo cheddar (ou queijo prato/americano)
4 pães de hambúrguer com gergelim
1/2 xícara de maionese
2 colheres de sopa de ketchup
1 colher de sopa de picles picadinho ou relish
2 colheres de chá de mostarda amarela
2 colheres de chá de água do picles
Fatias de picles, alface e rodelas de tomate a gosto""",
     """Molho: Misture a maionese, o ketchup, o picles picado, a mostarda e a água do picles em uma tigela e reserve na geladeira.
Carne: Divida a carne em 4 porções sem apertar demais e tempere com sal e pimenta-do-reino.
Chapa ou frigideira: Aqueça bem uma frigideira de ferro ou chapa em fogo médio-alto, coloque os discos de carne e achate levemente para formar uma crosta dourada.
Queijo: Cozinhe por cerca de 3 minutos, vire, coloque uma fatia de queijo em cima de cada carne e finalize por mais 2 a 3 minutos até o queijo derreter.
Pães e montagem: Toste levemente os pães na frigideira, passe o molho nos pães, coloque a carne com queijo, adicione alface, tomate e picles, e feche o lanche."""),

    ("Pica-Pau", "Torta Escocesa do Pica-Pau",
     "A clássica e tentadora torta escocesa do episódio \"O Biruta Escocês\" (ou \"Cozinha Caótica\"), perfeita para deixar qualquer pica-pau hipnotizado pelo cheiro.",
     60, 8, "Médio",
     """2 xícaras de farinha de trigo
150 g de manteiga gelada em cubos
3 colheres de sopa de açúcar
1 pitada de sal
4 a 5 colheres de sopa de água gelada
4 maçãs vermelhas descascadas e fatiadas
1/2 xícara de açúcar mascavo
1 colher de sopa de canela em pó
1 colher de sopa de suco de limão
1 colher de sopa de amido de milho
1 gema de ovo para pincelar""",
     """Misture a farinha, o açúcar, o sal e a manteiga gelada com a ponta dos dedos até formar uma farofa úmida.
Adicione a água gelada aos poucos até a massa ficar homogênea, embrulhe em plástico filme e leve à geladeira por 20 minutos.
Em uma tigela, misture as maçãs fatiadas com o açúcar mascavo, a canela, o suco de limão e o amido de milho.
Divida a massa em duas partes, abra a primeira com um rolo e forre o fundo e as laterais de uma forma de torta.
Despeje o recheio de maçãs temperadas sobre a massa na forma.
Abra a segunda metade da massa, corte em tiras e faça um trançado por cima do recheio, fechando bem as bordas.
Pincele a gema de ovo por cima da massa e asse em forno preaquecido a 180 °C por cerca de 35 a 40 minutos até dourar bem.
Retire do forno e deixe esfriar na janela (cuidado com pica-paus famintos!) antes de servir."""),

    ("Pucca", "Macarrão Jajangmyeon da Pucca",
     "O tradicional macarrão coreano com molho escuro de pasta de feijão preto, carne suína e legumes que o Garu e a Pucca adoram no restaurante Goh-Rong.",
     40, 4, "Médio",
     """400 g de macarrão fresco para jajangmyeon ou udon grosso
300 g de barriga de porco ou lombo suíno cortado em cubos pequenos
3 colheres de sopa de pasta de feijão preto coreana (chunjang)
1 cebola grande cortada em cubos médios
1/2 abobrinha cortada em cubos médios
1 batata média descascada e cortada em cubos pequenos
1 xícara de repolho cortado em quadrados médios
1/2 pepino japonês cortado em tiras bem finas (para finalizar)
2 colheres de sopa de óleo vegetal
1 colher de sopa de açúcar
1 colher de sopa de amido de milho dissolvido em 3 colheres de sopa de água
1 e 1/2 xícara de água ou caldo de legumes
Sal e pimenta-do-reino a gosto""",
     """Aqueça 1 colher de sopa de óleo em uma panela funda, adicione a pasta de feijão preto (chunjang) e frite em fogo baixo por 2 minutos mexendo sempre para tirar o amargor, depois reserve.
Na mesma panela com o restante do óleo, doure os cubos de carne suína temperados com uma pitada de sal e pimenta-do-reino.
Acrescente a cebola, a batata, a abobrinha e o repolho e refogue em fogo médio por cerca de 5 minutos até os legumes começarem a amaciar.
Junte a pasta de feijão preto frita e o açúcar, misture bem para envolver todos os ingredientes e despeje a água ou caldo.
Deixe cozinhar por 10 minutos até a batata ficar macia e adicione aos poucos o amido de milho dissolvido em água, mexendo até o molho ficar bem escuro, brilhante e encorpado.
Cozinhe o macarrão em água fervente conforme as instruções da embalagem, escorra bem e divida em tigelas fundas.
Cubra o macarrão com uma concha generosa do molho jajang quente e finalize com as tiras finas de pepino fresco por cima antes de servir."""),

    ("Ratatouille", "Ratatouille do Remy",
     "O prato camponês colorido que emocionou o temido crítico Anton Ego e trouxe memórias da infância direto para o salão do Gusteau's.",
     75, 4, "Médio",
     """1 berinjela média cortada em rodelas finas
2 abobrinhas italianas cortadas em rodelas finas
4 tomates maduros firmes cortados em rodelas finas
1 pimentão vermelho assado e sem pele
1 pimentão amarelo assado e sem pele
1 lata de tomate pelado
2 dentes de alho picados
1/2 cebola picada
3 colheres de sopa de azeite de oliva
Folhas de tomilho fresco e manjericão a gosto
Sal e pimenta-do-reino a gosto""",
     """Refogue a cebola e o alho no azeite até dourarem, adicione os pimentões assados e o tomate pelado e deixe apurar por 10 minutos.
Bata esse molho no liquidificador até ficar bem liso, tempere com sal, pimenta e manjericão e espalhe no fundo de uma assadeira redonda.
Intercale as rodelas de berinjela, abobrinha e tomate em espiral por cima do molho até preencher toda a forma.
Regue os legumes com um fio de azeite, salpique tomilho fresco, sal e pimenta-do-reino.
Cubra com papel manteiga recortado no tamanho da forma e asse em forno preaquecido a 180 °C por 45 minutos até os legumes ficarem macios."""),

    ("Scooby-Doo", "Sanduíche do Scooby-Doo",
     "A torre absurda de camadas de frios, queijos, salada e molhos que o Scooby-Doo e o Salsicha conseguem devorar em uma única mordida.",
     20, 4, "Fácil",
     """1 baguete grande ou 6 fatias grossas de pão de forma
150 g de presunto fatiado
150 g de peito de peru defumado fatiado
150 g de mortadela ou salame italiano fatiado
100 g de queijo prato fatiado
100 g de queijo cheddar fatiado
100 g de queijo suíço ou muçarela fatiado
4 folhas de alface americana crocante
1 tomate grande cortado em rodelas
1/2 cebola roxa em rodelas finas
6 fatias de picles de pepino
3 colheres de sopa de maionese
2 colheres de sopa de mostarda amarela
1 colher de sopa de ketchup
4 azeitonas verdes recheadas com pimentão (para o topo)
Palitos de madeira grandes (para firmar a torre)""",
     """Corte a baguete ao meio no sentido do comprimento (ou separe as fatias de pão de forma) e doure levemente a parte interna na frigideira ou sanduicheira.
Espalhe a maionese, a mostarda e o ketchup em todas as fatias de pão que serão usadas na montagem.
Sobre a base do pão, comece alternando camadas generosas de presunto, queijo prato, folhas de alface e rodelas de tomate.
Adicione uma fatia intermediária de pão, siga com camadas de peito de peru, queijo cheddar, salame, cebola roxa e picles.
Finalize com queijo suíço, feche com a tampa do pão e espete palitos de madeira atravessando todo o sanduíche com uma azeitona verde na ponta de cada palito para manter a torre de pé."""),

    ("Steven Universo", "Biscoitos Gatinho",
     "O sanduíche de sorvete em formato de gatinho com metade morango e metade baunilha que ativa os poderes do Steven.",
     50, 6, "Fácil",
     """1 xícara de farinha de trigo
1/3 de xícara de cacau em pó
1/2 xícara de açúcar
100 g de manteiga sem sal em temperatura ambiente
1 ovo
1 colher de chá de essência de baunilha
1 pitada de sal
300 ml de sorvete de morango
300 ml de sorvete de creme ou baunilha""",
     """Bata a manteiga com o açúcar até formar um creme claro, junte o ovo e a baunilha e misture bem.
Adicione a farinha de trigo, o cacau em pó e o sal, misturando até obter uma massa homogênea de biscoito de chocolate.
Abra a massa com um rolo entre duas folhas de papel manteiga, corte 12 biscoitos em formato de cabeça de gato e leve para gelar por 15 minutos.
Asse em forno preaquecido a 180 °C por 12 minutos e deixe esfriar completamente.
Monte cada sanduíche colocando uma camada de sorvete de morango de um lado e sorvete de baunilha do outro entre dois biscoitos e leve ao congelador por 30 minutos antes de servir."""),
]


# Cena do desenho em que cada receita aparece (chave = título da receita).
# Estes dados NÃO ficam no banco: são só informação de exibição, então não
# exigem migração. A imagem em si é um arquivo que você salva em
# app/static/images/cenas/<slug-do-titulo>.jpg (veja o README dessa pasta).
#   episodio: temporada/episódio onde o prato aparece
#   cena:     o que acontece na cena (também serve de texto alternativo)
#   credito:  dono dos direitos da imagem
CENAS = {
    "Bolinhos da Tiana": {
        "episodio": "Filme “A Princesa e o Sapo” (2009)",
        "cena": "Tiana prepara os tradicionais beignets cobertos com açúcar de confeiteiro e mel.",
        "credito": "Walt Disney Animation Studios (Disney)",
    },
    "Hambúrguer de Siri": {
        "episodio": "T1E1 “Help Wanted”",
        "cena": "Bob Esponja prepara os primeiros Hambúrgueres de Siri na chapa do Siri Cascudo.",
        "credito": "Nickelodeon (Paramount)",
    },
    "Lasanha do Garfield": {
        "episodio": "T1E1 “Peace & Quiet”",
        "cena": "Garfield devora uma travessa inteira de lasanha recém-saída do forno.",
        "credito": "Paws, Inc. / Nickelodeon (Paramount)",
    },
    "Panqueca de Bacon": {
        "episodio": "T4E16 “Burning Low”",
        "cena": "Jake faz panquecas de bacon e canta a música “Bacon Pancakes”.",
        "credito": "Cartoon Network (Warner Bros. Discovery)",
    },
    "Ramen Ichiraku Caseiro": {
        "episodio": "Ep. 1 “Enter: Naruto Uzumaki!”",
        "cena": "Iruka leva Naruto para comer ramen no Ichiraku.",
        "credito": "Masashi Kishimoto / Shueisha, TV Tokyo, Pierrot",
    },
    "Donut Rosa do Homer": {
        "episodio": "T7E6 “Treehouse of Horror VI”",
        "cena": "Homer com a rosquinha colossal da Lard Lad Donuts.",
        "credito": "20th Television (Disney)",
    },
    "Hambúrguer do Krusty": {
        "episodio": "T17E3 “Milhouse of Sand and Fog”",
        "cena": "Krusty apresenta o gigantesco hambúrguer do Krusty Burger.",
        "credito": "20th Television (Disney)",
    },
    "Torta Escocesa do Pica-Pau": {
        "episodio": "T1E7 “The Screwdriver” (O Biruta Escocês)",
        "cena": "Pica-Pau é hipnotizado pelo aroma da torta escocesa.",
        "credito": "Walter Lantz Productions / Universal",
    },
    "Macarrão Jajangmyeon da Pucca": {
        "episodio": "T1E1 “Funny Love Eruption”",
        "cena": "Os chefs do restaurante Goh-Rong preparam tigelas de macarrão jajangmyeon enquanto Pucca persegue Garu.",
        "credito": "VOOZ Character System / Jetix (Disney)",
    },
    "Ratatouille do Remy": {
        "episodio": "Filme “Ratatouille” (2007)",
        "cena": "Remy serve o ratatouille ao crítico gastronômico Anton Ego no restaurante Gusteau's.",
        "credito": "Disney / Pixar",
    },
    "Sanduíche do Scooby-Doo": {
        "episodio": "T1E1 “What a Night for a Knight”",
        "cena": "Scooby-Doo e Salsicha montam e devoram um sanduíche gigante de vários andares.",
        "credito": "Hanna-Barbera / Warner Bros. Discovery",
    },
    "Biscoitos Gatinho": {
        "episodio": "T1E1 “Gem Glow”",
        "cena": "Steven comemora ao encontrar os últimos sanduíches de sorvete Cookie Cat.",
        "credito": "Cartoon Network (Warner Bros. Discovery)",
    },
}