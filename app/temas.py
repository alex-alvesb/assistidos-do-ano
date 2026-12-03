"""Temas de cada obra, em português: gêneros do TMDB + palavras-chave traduzidas.

Os gêneros vêm pelo ID (iguais para filmes e séries). As palavras-chave do TMDB
vêm em inglês: só entram as que estão no dicionário PALAVRAS (o resto é ruído
ou repetitivo, como "based on manga" num anime).
"""

# IDs de gênero do TMDB -> tema(s). Séries usam gêneros combinados, que viram dois.
GENEROS = {
    28: ["Ação"], 12: ["Aventura"], 35: ["Comédia"], 80: ["Crime"],
    99: ["Documentário"], 18: ["Drama"], 10751: ["Família"], 14: ["Fantasia"],
    36: ["História"], 27: ["Terror"], 10402: ["Música"], 9648: ["Mistério"],
    10749: ["Romance"], 878: ["Ficção científica"], 53: ["Suspense"],
    10752: ["Guerra"], 37: ["Faroeste"],
    # séries
    10759: ["Ação", "Aventura"], 10762: ["Infantil"],
    # "Sci-Fi & Fantasy" vira só Fantasia: a ficção científica vem pelas palavras-chave
    10765: ["Fantasia"],
    10766: ["Novela"], 10768: ["Guerra", "Política"], 10764: ["Reality"],
    # 16 (Animação) e 10770 (Filme de TV) ficam de fora: o tipo da obra já diz isso
}

# palavra-chave do TMDB (em minúsculas) -> tema
PALAVRAS = {
    # estilos e público (anime)
    "shounen": "Shonen", "shonen": "Shonen", "seinen": "Seinen", "shoujo": "Shoujo",
    "shojo": "Shoujo", "josei": "Josei", "isekai": "Isekai", "slice of life": "Cotidiano",
    "iyashikei": "Cotidiano", "mecha": "Mecha", "giant robot": "Mecha", "harem": "Harém",
    "reverse harem": "Harém", "ecchi": "Ecchi", "magical girl": "Garota mágica",
    "mahou shoujo": "Garota mágica", "battle royale": "Battle royale",
    "reincarnation": "Reencarnação", "transported to another world": "Isekai",
    "overpowered protagonist": "Protagonista apelão", "overpowered main character": "Protagonista apelão",
    "tournament": "Torneio", "game show": "Torneio", "virtual reality": "Realidade virtual",
    "vrmmo": "Realidade virtual", "video game": "Games", "based on video game": "Baseado em game",
    "gamer": "Games",
    # ação, luta e heróis
    "superhero": "Super-herói", "super power": "Superpoderes", "superpowers": "Superpoderes",
    "superhuman": "Superpoderes", "anti-hero": "Anti-herói", "vigilante": "Justiceiro",
    "martial arts": "Artes marciais", "kung fu": "Artes marciais", "fighting": "Luta",
    "hand to hand combat": "Luta", "sword fight": "Espadas", "swordsman": "Espadas",
    "samurai": "Samurai", "ninja": "Ninja", "assassin": "Assassinos", "hitman": "Assassinos",
    "contract killer": "Assassinos", "mercenary": "Mercenários", "spy": "Espionagem",
    "espionage": "Espionagem", "secret agent": "Espionagem", "heist": "Assalto",
    "bank robbery": "Assalto", "car chase": "Perseguição", "street racing": "Corrida",
    "racing": "Corrida", "revenge": "Vingança", "vengeance": "Vingança",
    "marvel cinematic universe (mcu)": "MCU", "dc extended universe (dceu)": "DC",
    "dc universe (dcu)": "DC", "based on comic": "Baseado em HQ", "comic book": "Baseado em HQ",
    "based on graphic novel": "Baseado em HQ",
    # crime e investigação
    "detective": "Detetive", "private detective": "Detetive", "investigation": "Investigação",
    "murder investigation": "Investigação", "police": "Policial", "police detective": "Policial",
    "cop": "Policial", "serial killer": "Serial killer", "murder": "Assassinato",
    "mafia": "Máfia", "yakuza": "Máfia", "gangster": "Máfia", "organized crime": "Máfia",
    "gang": "Gangues", "delinquent": "Delinquentes", "prison": "Prisão", "conspiracy": "Conspiração",
    "corruption": "Corrupção", "whodunit": "Investigação", "kidnapping": "Sequestro",
    "drug trafficking": "Tráfico", "drugs": "Drogas",
    # sobrenatural e terror
    "supernatural": "Sobrenatural", "demon": "Demônios", "demons": "Demônios",
    "possession": "Possessão", "exorcism": "Exorcismo", "ghost": "Fantasmas", "haunted house": "Casa assombrada",
    "curse": "Maldição", "witch": "Bruxaria", "witchcraft": "Bruxaria", "magic": "Magia",
    "sorcery": "Magia", "wizard": "Magia", "vampire": "Vampiros", "werewolf": "Lobisomem",
    "zombie": "Zumbis", "zombies": "Zumbis", "monster": "Monstros", "creature": "Monstros",
    "kaiju": "Kaiju", "giant monster": "Kaiju", "slasher": "Slasher", "gore": "Gore",
    "body horror": "Horror corporal", "found footage": "Found footage", "cult": "Seitas",
    "occult": "Ocultismo", "psychological horror": "Terror psicológico", "folk horror": "Folk horror",
    "dark fantasy": "Fantasia sombria", "afterlife": "Vida após a morte", "death": "Morte",
    "grim reaper": "Morte", "gods": "Deuses", "mythology": "Mitologia", "greek mythology": "Mitologia",
    "dragon": "Dragões", "elves": "Elfos", "elf": "Elfos", "fairy tale": "Conto de fadas",
    # ficção científica
    "time travel": "Viagem no tempo", "time loop": "Loop temporal", "multiverse": "Multiverso",
    "parallel world": "Multiverso", "alternate reality": "Multiverso", "dystopia": "Distopia",
    "post-apocalyptic future": "Pós-apocalíptico", "post-apocalyptic": "Pós-apocalíptico",
    "apocalypse": "Apocalipse", "end of the world": "Apocalipse", "cyberpunk": "Cyberpunk",
    "artificial intelligence (a.i.)": "Inteligência artificial", "artificial intelligence": "Inteligência artificial",
    "android": "Androides", "robot": "Robôs", "cyborg": "Ciborgues", "space": "Espaço",
    "outer space": "Espaço", "space travel": "Espaço", "astronaut": "Espaço", "alien": "Alienígenas",
    "alien invasion": "Alienígenas", "extraterrestrial": "Alienígenas", "clone": "Clones",
    "genetic engineering": "Experimentos", "experiment": "Experimentos", "mad scientist": "Experimentos",
    "science": "Ciência", "scientist": "Ciência", "survival": "Sobrevivência", "virus": "Epidemia",
    "pandemic": "Epidemia", "dinosaur": "Dinossauros", "mutant": "Mutantes", "mutation": "Mutantes",
    # drama, romance e relações
    "friendship": "Amizade", "family": "Família", "family relationships": "Família",
    "father son relationship": "Família", "mother daughter relationship": "Família",
    "father daughter relationship": "Família", "brother brother relationship": "Família",
    "siblings": "Família", "found family": "Família escolhida", "coming of age": "Amadurecimento",
    "love": "Romance", "romantic comedy": "Comédia romântica", "romcom": "Comédia romântica",
    "love triangle": "Triângulo amoroso", "first love": "Primeiro amor", "marriage": "Casamento",
    "wedding": "Casamento", "divorce": "Casamento", "teenager": "Adolescentes",
    "high school": "Escolar", "school": "Escolar", "school life": "Escolar", "student": "Escolar",
    "teacher": "Professores", "classroom": "Escolar", "university": "Faculdade", "college": "Faculdade",
    "bullying": "Bullying", "loneliness": "Solidão", "grief": "Luto", "depression": "Saúde mental",
    "mental illness": "Saúde mental", "trauma": "Trauma", "redemption": "Redenção",
    "sacrifice": "Sacrifício", "betrayal": "Traição", "power struggle": "Disputa de poder",
    "politics": "Política", "workplace": "Ambiente de trabalho", "office": "Ambiente de trabalho",
    "work": "Ambiente de trabalho",
    # comédia e tom
    "parody": "Paródia", "spoof": "Paródia", "satire": "Sátira", "dark comedy": "Humor negro",
    "black comedy": "Humor negro", "absurd humor": "Humor absurdo", "absurdism": "Humor absurdo",
    "surreal": "Surreal", "surrealism": "Surreal", "slapstick comedy": "Pastelão",
    "slapstick": "Pastelão", "buddy comedy": "Comédia de parceria", "buddy cop": "Comédia de parceria",
    "mockumentary": "Falso documentário", "gag humor": "Humor absurdo", "sitcom": "Sitcom",
    "psychological": "Psicológico", "psychological thriller": "Thriller psicológico",
    "mind game": "Jogos mentais", "strategy": "Estratégia", "battle of wits": "Jogos mentais",
    "twist ending": "Final surpreendente", "plot twist": "Final surpreendente",
    "nonlinear timeline": "Narrativa não linear", "violence": "Violência",
    # cenários e temas variados
    "medieval": "Medieval", "middle ages": "Medieval", "historical": "Histórico",
    "period drama": "Histórico", "feudal japan": "Japão feudal", "world war ii": "Segunda Guerra",
    "war": "Guerra", "soldier": "Militar", "military": "Militar", "army": "Militar",
    "pirate": "Piratas", "pirates": "Piratas", "treasure hunt": "Caça ao tesouro",
    "road trip": "Viagem", "journey": "Jornada", "quest": "Jornada", "small town": "Cidade pequena",
    "sports": "Esportes", "basketball": "Esportes", "soccer": "Esportes", "football (soccer)": "Esportes",
    "baseball": "Esportes", "boxing": "Boxe", "wrestling": "Luta livre", "volleyball": "Esportes",
    "cooking": "Culinária", "food": "Culinária", "chef": "Culinária", "restaurant": "Culinária",
    "musician": "Música", "band": "Música", "idol": "Ídolos", "dance": "Dança",
    "biography": "Biografia", "biopic": "Biografia", "based on true story": "Baseado em fatos reais",
    "true story": "Baseado em fatos reais", "based on novel or book": "Baseado em livro",
    "based on novel": "Baseado em livro", "based on light novel": "Light novel",
    "christmas": "Natal", "holiday": "Feriado", "animals": "Animais", "dog": "Animais",
    "cat": "Animais", "talking animal": "Animais falantes", "anthropomorphism": "Animais falantes",
    "shark": "Tubarões", "toy": "Brinquedos", "car": "Carros", "cars": "Carros",
    "anthology": "Antologia", "musical": "Musical",
    "game": "Jogos", "death game": "Jogo mortal", "deadly game": "Jogo mortal",
}

# palavras-chave que não viram tema e nem precisam de tradução (ruído)
IGNORAR = {"duringcreditsstinger", "aftercreditsstinger", "based on manga", "anime",
           "woman director", "based on anime", "adult animation", "3d animation",
           "live action remake", "based on web novel", "based on webcomic or webtoon",
           "sequel", "prequel", "remake", "reboot", "spin off", "spin-off", "based on manhwa",
           "animation", "cartoon", "cartoons", "computer animation", "time skip", "miniseries"}

# Segunda leva: palavras mais comuns na sua coleção que ainda não tinham tradução
PALAVRAS.update({
    "villain": "Vilões", "super villain": "Vilões", "supervillain": "Vilões", "master villain": "Vilões",
    "secret identity": "Identidade secreta", "dual identity": "Identidade secreta",
    "double life": "Identidade secreta", "alter ego": "Identidade secreta", "anti hero": "Anti-herói",
    "female protagonist": "Protagonista feminina", "strong woman": "Protagonista feminina",
    "supernatural horror": "Terror sobrenatural", "horror spoof": "Paródia", "horror parody": "Paródia",
    "superhero parody": "Paródia", "spoof film": "Paródia", "secret organization": "Organização secreta",
    "japanese high school": "Escolar", "high school student": "Escolar", "high school romance": "Escolar",
    "high school comedy": "Escolar", "high school rivalry": "Escolar", "boarding school": "Escolar",
    "middle school": "Escolar", "japanese junior high schooler": "Escolar", "school club": "Escolar",
    "bukatsu": "Escolar", "magic school": "Escola de magia",
    "fantasy world": "Fantasia", "high fantasy": "Fantasia", "urban fantasy": "Fantasia urbana",
    "sword and sorcery": "Fantasia", "science fantasy": "Fantasia", "dark fairy tale": "Conto de fadas",
    "based on fairy tale": "Conto de fadas", "modern fairy tale": "Conto de fadas",
    "loss of loved one": "Luto", "death in family": "Luto", "family tragedy": "Luto", "grieving": "Luto",
    "neo-noir": "Noir", "film noir": "Noir", "femme fatale": "Noir",
    "masked superhero": "Super-herói", "superhero team": "Super-herói", "teen superhero": "Super-herói",
    "superhero teamup": "Super-herói", "female superhero": "Super-herói", "masked hero": "Super-herói",
    "superhuman abilities": "Superpoderes", "supernatural ability": "Superpoderes",
    "supernatural power": "Superpoderes", "psychic power": "Superpoderes", "power awakening": "Superpoderes",
    "training": "Treinamento", "martial arts training": "Treinamento", "training camp": "Treinamento",
    "karate": "Artes marciais", "weed": "Drogas", "drug use": "Drogas", "drug": "Drogas",
    "taking drugs": "Drogas", "party drugs": "Drogas", "stoner comedy": "Drogas", "drug dealer": "Tráfico",
    "drug crime": "Tráfico", "twins": "Gêmeos", "twin brother": "Gêmeos", "evil twin": "Gêmeos",
    "tragic": "Tragédia", "tragedy": "Tragédia", "tragic hero": "Tragédia", "god": "Deuses",
    "sign languages": "Língua de sinais", "hearing impaired": "Língua de sinais",
    "ape": "Macacos", "gorilla": "Macacos", "chimpanzee": "Macacos", "orangutan": "Macacos",
    "primate": "Macacos", "monkey": "Macacos", "animal human friendship": "Animais",
    "talking to animals": "Animais falantes", "anthropomorphic animal": "Animais falantes",
    "philosophical": "Filosófico", "existentialism": "Filosófico", "philosophy": "Filosófico",
    "crude humor": "Humor adulto", "sexual humor": "Humor adulto", "raunchy": "Humor adulto",
    "gross out": "Humor adulto", "sex comedy": "Humor adulto", "stag night": "Despedida de solteiro",
    "saving the world": "Salvar o mundo", "global threat": "Salvar o mundo",
    "crime fighter": "Justiceiro", "masked vigilante": "Justiceiro", "vigilante justice": "Justiceiro",
    "vigilantism": "Justiceiro", "terrorism": "Terrorismo", "escape": "Fuga", "fugitive": "Fuga",
    "on the run": "Fuga", "combat": "Luta", "fight": "Luta", "battle": "Luta", "epic battle": "Luta",
    "college student": "Faculdade", "law school": "Faculdade", "friends": "Amizade",
    "male friendship": "Amizade", "female friendship": "Amizade", "best friend": "Amizade",
    "buddy": "Amizade", "buddies": "Amizade", "bromance": "Amizade", "childhood friends": "Amizade",
    "enemies to friends": "Amizade", "teamwork": "Trabalho em equipe", "team up": "Trabalho em equipe",
    "band of misfits": "Trabalho em equipe", "ragtag": "Trabalho em equipe",
    "live action and animation": "Live-action com animação", "cgi-live action hybrid": "Live-action com animação",
    "part live action": "Live-action com animação", "undercover cop": "Infiltrado", "undercover": "Infiltrado",
    "sibling relationship": "Família", "sisters": "Família", "brother sister relationship": "Família",
    "brother sister": "Família", "parent child relationship": "Família", "mother son relationship": "Família",
    "parenting": "Família", "single father": "Família", "single mother": "Família",
    "dysfunctional family": "Família disfuncional", "broken family": "Família disfuncional",
    "family conflict": "Família disfuncional", "sword": "Espadas", "swordplay": "Espadas",
    "katana": "Espadas", "legendary sword": "Espadas", "satanic cult": "Seitas", "religious cult": "Seitas",
    "satanism": "Seitas", "satanist": "Seitas", "amnesia": "Amnésia", "memory loss": "Amnésia",
    "portal": "Multiverso", "interdimensional travel": "Multiverso", "alternate universe": "Multiverso",
    "alternative reality": "Multiverso", "alternate dimension": "Multiverso", "parallel universe": "Multiverso",
    "multiple realms": "Multiverso", "fbi": "Espionagem", "central intelligence agency (cia)": "Espionagem",
    "government agent": "Espionagem", "secret mission": "Espionagem", "british spy": "Espionagem",
    "halloween": "Halloween", "halloween night": "Halloween", "rescue": "Resgate", "rescue mission": "Resgate",
    "contagion": "Epidemia", "infection": "Epidemia", "epidemic": "Epidemia", "plague": "Epidemia",
    "disease": "Epidemia", "nightmare": "Sonhos", "dreams": "Sonhos", "dream": "Sonhos",
    "dreamscape": "Sonhos", "hallucination": "Alucinações", "hallucinations": "Alucinações",
    "stalker": "Perseguidor", "husband wife relationship": "Casamento", "marriage crisis": "Casamento",
    "disappearance": "Desaparecimento", "missing person": "Desaparecimento", "missing child": "Desaparecimento",
    "missing daughter": "Desaparecimento", "mysterious disappearance": "Desaparecimento",
    "home invasion": "Invasão de casa", "paranoia": "Paranoia", "good versus evil": "Bem contra o mal",
    "bumbling detective": "Detetive", "eccentric detective": "Detetive", "detective agency": "Detetive",
    "young detective": "Detetive", "private investigator": "Detetive", "private eye": "Detetive",
    "demonic possession": "Possessão", "alien life-form": "Alienígenas", "alien contact": "Alienígenas",
    "evil alien": "Alienígenas", "alien encounter": "Alienígenas", "aliens": "Alienígenas",
    "first contact": "Alienígenas", "alien planet": "Alienígenas", "alien race": "Alienígenas",
    "spaceship": "Espaço", "space adventure": "Espaço", "space opera": "Espaço", "space battle": "Espaço",
    "space exploration": "Espaço", "spacecraft": "Espaço", "wormhole": "Espaço", "black hole": "Espaço",
    "space station": "Espaço", "science fiction": "Ficção científica", "sci-fi horror": "Terror sci-fi",
    "class differences": "Desigualdade social", "social class": "Desigualdade social",
    "social inequality": "Desigualdade social", "warrior": "Guerreiros", "lesbian": "LGBT+", "lgbt": "LGBT+",
    "gay theme": "LGBT+", "male homosexuality": "LGBT+", "chosen one": "Destino", "destiny": "Destino",
    "prophecy": "Destino", "fate": "Destino", "based on toy": "Brinquedos", "police corruption": "Corrupção",
    "political corruption": "Corrupção", "hostage": "Sequestro", "criminal underworld": "Máfia",
    "crime boss": "Máfia", "mob family": "Máfia", "mobster": "Máfia", "bratva (russian mafia)": "Máfia",
    "gokudo": "Máfia", "psychopath": "Psicopatas", "sociopath": "Psicopatas", "sadistic psychopath": "Psicopatas",
    "car race": "Corrida", "grand prix": "Corrida", "japanese folklore": "Folclore japonês",
    "youkai": "Folclore japonês", "yurei": "Folclore japonês", "breaking the fourth wall": "Metalinguagem",
    "meta humor": "Metalinguagem", "taisho period": "Histórico", "historical fiction": "Histórico",
    "historical event": "Histórico", "edo period": "Japão feudal", "princess": "Realeza", "kingdom": "Realeza",
    "queen": "Realeza", "emperor": "Realeza", "knight": "Medieval", "dungeon": "Dungeons",
    "dungeon crawling": "Dungeons", "dungeons and dragons": "Dungeons", "desert": "Deserto",
    "gourmet": "Culinária", "gastronomy": "Culinária", "celebrity": "Fama", "fame": "Fama",
    "popstar": "Fama", "show business": "Fama", "immortality": "Imortalidade", "immortal": "Imortalidade",
    "atomic bomb": "Armas nucleares", "nuclear weapons": "Armas nucleares", "atomic bomb test": "Armas nucleares",
    "nuclear war": "Armas nucleares", "magic realism": "Realismo mágico", "children cartoon": "Infantil",
    "kids": "Infantil", "doctor": "Medicina", "hospital": "Medicina", "medical research": "Medicina",
    "religion": "Religião", "christianity": "Religião", "religion and supernatural": "Religião",
    "devil": "Diabo", "deal with the devil": "Diabo", "faustian pact": "Diabo", "soul selling": "Diabo",
    "bounty hunter": "Caçador de recompensas", "action comedy": "Comédia de ação",
    "racism": "Racismo", "white supremacy": "Racismo", "ku klux klan": "Racismo", "slavery": "Racismo",
    "female assassin": "Assassinos", "professional assassin": "Assassinos",
    "alternate timeline": "Viagem no tempo", "time paradox": "Viagem no tempo", "time machine": "Viagem no tempo",
    "changing the past or future": "Viagem no tempo", "time-manipulation": "Viagem no tempo",
    "time warp": "Viagem no tempo", "butterfly effect": "Viagem no tempo", "groundhog day": "Loop temporal",
    "discrimination": "Preconceito", "cabin": "Cabana isolada", "toxic relationship": "Relacionamento abusivo",
    "abusive relationship": "Relacionamento abusivo", "ballerina": "Balé", "ballet": "Balé",
    "ballet dancer": "Balé", "paranormal": "Paranormal", "paranormal activity": "Paranormal",
    "paranormal phenomena": "Paranormal", "psychic medium": "Paranormal", "clairvoyant": "Paranormal",
    "spiritism": "Paranormal", "cursed object": "Maldição", "cursed video": "Maldição", "cursed": "Maldição",
    "murder mystery": "Investigação", "crime investigation": "Investigação",
    "homicide investigation": "Investigação", "police investigation": "Investigação",
    "criminal investigation": "Investigação", "mystery thriller": "Mistério",
    "exotic island": "Ilha", "mysterious island": "Ilha", "tropical island": "Ilha", "island": "Ilha",
    "swashbuckler": "Piratas", "pirate ship": "Piratas", "steampunk": "Steampunk",
    "league of legends": "Baseado em game", "mmorpg": "Games", "virtual world": "Realidade virtual",
    "level up": "Games", "archaeologist": "Arqueologia", "archeology": "Arqueologia", "feminism": "Feminismo",
    "female empowerment": "Feminismo", "social satire": "Sátira", "satirical": "Sátira",
    "nazism": "Segunda Guerra", "world war iii": "Guerra", "civil war": "Guerra", "naval battle": "Guerra",
    "naval combat": "Guerra", "kamikaze": "Guerra", "demon hunter": "Demônios", "demon slayer": "Demônios",
    "demon lord": "Demônios", "shinigami": "Demônios", "robbery": "Assalto", "armed robbery": "Assalto",
    "getaway driver": "Assalto", "hollywood": "Cinema", "movie business": "Cinema", "filmmaking": "Cinema",
    "old hollywood": "Cinema", "mage": "Magia", "sorcerer": "Magia", "magician": "Magia",
    "wasteland": "Pós-apocalíptico", "godzilla": "Kaiju", "tokusatsu": "Tokusatsu",
    "housework": "Cotidiano", "stay-at-home husband": "Cotidiano", "mythical creature": "Criaturas mágicas",
    "magical creature": "Criaturas mágicas", "supernatural creature": "Criaturas mágicas",
    "mind control": "Controle mental", "hypnosis": "Controle mental", "hypnotism": "Controle mental",
    "transhumanism": "Ciborgues", "cybernetics": "Ciborgues", "cybernetic enhancements": "Ciborgues",
    "robot girl": "Androides", "sentient machine": "Androides", "human vs machines": "Androides",
    "android horror": "Androides", "robot fighting": "Robôs", "shapeshifting": "Metamorfose",
    "black ops": "Militar", "commando": "Militar", "ex soldier": "Militar", "soldiers": "Militar",
    "zoo": "Animais", "animal attack": "Animais", "evil corporation": "Conspiração",
    "corporate conspiracy": "Conspiração", "addiction": "Vícios", "substance abuse": "Vícios",
    "alcoholism": "Vícios", "sobriety": "Vícios", "teen comedy": "Adolescentes", "teen drama": "Adolescentes",
    "teenage romance": "Adolescentes", "teen adventure": "Adolescentes", "teenage girl": "Adolescentes",
    "teenage boy": "Adolescentes", "adolescence": "Adolescentes", "political intrigue": "Política",
    "political thriller": "Política", "politician": "Política", "body swap": "Troca de corpos",
    "tragic romance": "Romance trágico", "dark romance": "Romance trágico", "old west": "Faroeste",
    "survival horror": "Sobrevivência", "struggle for survival": "Sobrevivência",
    "survival adventure": "Sobrevivência", "kraken": "Monstros", "beast": "Monstros", "monsters": "Monstros",
    "giant creature": "Monstros", "screwball comedy": "Humor absurdo", "anarchic comedy": "Humor absurdo",
    "gag comedy": "Humor absurdo", "absurdist": "Humor absurdo", "absurd": "Humor absurdo",
    "office politics": "Ambiente de trabalho", "premonition": "Morte", "near-death experience": "Morte",
    "cheating death": "Morte", "supernatural thriller": "Sobrenatural", "supernatural comedy": "Sobrenatural",
    "supernatural battle": "Sobrenatural", "supernatural force": "Sobrenatural",
    "supernatural phenomena": "Sobrenatural", "thriller": "Suspense", "action thriller": "Suspense",
    "suspense": "Suspense", "suspenseful": "Suspense", "revenge thriller": "Vingança",
    "avenging father": "Vingança", "comedy": "Comédia", "adventure": "Aventura", "adventurer": "Aventura",
    "romance": "Romance", "romantic": "Romance", "horror": "Terror", "fantasy": "Fantasia",
    "action": "Ação", "music": "Música", "concert": "Música", "singer": "Música", "pop music": "Música",
    "rock band": "Música", "zombie apocalypse": "Zumbis", "undead": "Zumbis",
    "vampire hunter (slayer)": "Vampiros", "screenlife": "Found footage", "pov (point of view)": "Found footage",
    "pseudo-documentary": "Falso documentário", "faux documentary": "Falso documentário",
    "home movie footage": "Found footage", "super 8mm footage": "Found footage",
    "inspirational": "Inspirador", "personal growth": "Amadurecimento", "hero's journey": "Jornada",
    "travel": "Viagem", "underdog": "Azarão", "competition": "Competição", "rivalry": "Rivalidade",
    "rivals": "Rivalidade", "nemesis": "Rivalidade", "mental health": "Saúde mental",
    "mental breakdown": "Saúde mental", "insanity": "Saúde mental", "madness": "Saúde mental",
    "schizophrenia": "Saúde mental", "dementia": "Saúde mental", "going insane": "Saúde mental",
    "orphan": "Órfãos", "orphanage": "Órfãos", "orphan siblings": "Órfãos",
})

MINIMO = 5
MAXIMO = 8


def temas(detalhes: dict, palavras_chave: list[dict]) -> tuple[list[str], list[str]]:
    """Retorna (temas, palavras não traduzidas) a partir da resposta do TMDB."""
    resultado: list[str] = []

    def add(tema: str) -> None:
        if tema not in resultado and len(resultado) < MAXIMO:
            resultado.append(tema)

    for g in detalhes.get("genres", []):
        for tema in GENEROS.get(g.get("id"), []):
            add(tema)
    sem_traducao = []
    for k in palavras_chave:
        nome = (k.get("name") or "").strip().lower()
        if nome in PALAVRAS:
            add(PALAVRAS[nome])
        elif nome not in IGNORAR:
            sem_traducao.append(nome)
    return resultado, sem_traducao


def buscar_temas(tmdb, tmdb_id: int, media: str) -> tuple[list[str], list[str]]:
    """tmdb é a função que chama a API (recebe caminho e parâmetros, devolve o JSON)."""
    detalhes = tmdb(f"/{media}/{tmdb_id}")
    kw = tmdb(f"/{media}/{tmdb_id}/keywords")
    lista = kw.get("keywords") or kw.get("results") or []  # filme usa "keywords", série "results"
    return temas(detalhes, lista)
