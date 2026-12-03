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
    10759: ["Ação", "Aventura"], 10762: ["Infantil"], 10765: ["Ficção científica", "Fantasia"],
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
    "remake": "Remake", "sequel": "Sequência", "reboot": "Reboot", "spin off": "Spin-off",
    "spin-off": "Spin-off", "anthology": "Antologia", "musical": "Musical",
    "game": "Jogos", "death game": "Jogo mortal", "deadly game": "Jogo mortal",
}

# palavras-chave que não viram tema e nem precisam de tradução (ruído)
IGNORAR = {"duringcreditsstinger", "aftercreditsstinger", "based on manga", "anime",
           "woman director", "based on anime", "adult animation", "3d animation",
           "live action remake", "based on web novel", "based on webcomic or webtoon"}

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
