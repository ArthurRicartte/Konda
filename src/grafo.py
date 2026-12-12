from pathlib import Path
import unicodedata
import rdflib
import owlrl

COBRA_NS = "http://exemplo.org/cobras#"


#Caso o usuário digite com acentos e palavras no plural:
def normalizar(texto: str) -> str:
    # Remove acentos e cedilha. ex: peçonhentas -> peconhentas
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", texto.lower().strip())
        if unicodedata.category(c) != "Mn"
    )
    # Remove 's' final simples para casar plural com singular (ex: "peconhentas" -> "peconhenta")
    if len(sem_acento) > 4 and sem_acento.endswith("s"):
        sem_acento = sem_acento[:-1]
    return sem_acento

#Função responsável por pegar apenas os "nomes", a uri é bem grande, mas poucas palavras (3) são importantes para esse script
def nome_curto(termo) -> str:
    if isinstance(termo, rdflib.Literal):
        return f'"{termo}"'
    texto = str(termo)
    return texto.split("#")[-1] if "#" in texto else texto.split("/")[-1]

#Responsável por realizar a inferência do grafo
def carregar_ontologia(caminho_ttl: Path | None = None) -> rdflib.Graph:
    if caminho_ttl is None:
        caminho_ttl = "data/OntoSerpentes.ttl"
    g = rdflib.Graph()
    g.parse(caminho_ttl, format="turtle")
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    return g

#Extrai o subgrado refente a pergunta do usuário
def extrair_subgrafo(g: rdflib.Graph, termos: list[str]) -> str:
    triplas = set()

    for termo in termos:
        termo_limpo = normalizar(termo)
        if not termo_limpo:
            continue

        # Busca qualquer entidade que bata com o termo e traz suas conexões (1 salto)
        query = f"""
        PREFIX cobra: <{COBRA_NS}>
        SELECT DISTINCT ?sujeito ?predicado ?objeto WHERE {{
            ?sujeito ?pred ?val .
            FILTER(CONTAINS(LCASE(STR(?sujeito)), "{termo_limpo}") || CONTAINS(LCASE(STR(?val)), "{termo_limpo}"))
            ?sujeito ?predicado ?objeto .
        }}
        """
        qtd_triplas_encontradas = 0;
        for s, p, o in g.query(query):
            # Mantém apenas termos do domínio (ignora metadados internos do OWL/RDFS)
            if str(p).startswith(COBRA_NS) or str(p).endswith("#type"):
                if isinstance(o, rdflib.URIRef) and not str(o).startswith(COBRA_NS):
                    continue
                triplas.add(f"({nome_curto(s)}) -[{nome_curto(p)}]-> ({nome_curto(o)})")
                qtd_triplas_encontradas += 1
        print(f"Triplas carregadas para {termo} : {qtd_triplas_encontradas} triplas")

    return "\n".join(sorted(triplas))

