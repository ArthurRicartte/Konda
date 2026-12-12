#Cadeia de testes para verificar a ontologia

from pathlib import Path
import rdflib
import owlrl

CAMINHO_TTL = "data/OntoSerpentes.ttl"

# 1. Carrega a ontologia e aplica raciocínio OWL-RL
g = rdflib.Graph()
g.parse(CAMINHO_TTL, format="turtle")
triplas_iniciais = len(g)

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
print(f"Triplas carregadas: {triplas_iniciais} | Após inferência OWL-RL: {len(g)}\n")

PREFIXOS = """
PREFIX cobra: <http://exemplo.org/cobras#>
PREFIX rdf:   <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs:  <http://www.w3.org/2000/01/rdf-schema#>
"""

# ------------------------------------------------------------------------------
# Consulta 1: Inferência de Hierarquia (Peconhenta -> Viperidae e Elapidae)
# Note que nenhuma instância foi declarada diretamente como cobra:Peconhenta,
# o SPARQL encontra todas graças ao rdfs:subClassOf + owlrl.
# ------------------------------------------------------------------------------
q1 = PREFIXOS + """
SELECT ?nome ?cientifico ?pais ?risco
WHERE {
    ?s a cobra:Peconhenta ;
       cobra:nomePopular ?nome ;
       cobra:nomeCientifico ?cientifico ;
       cobra:paisOrigem ?pais ;
       cobra:nivelRiscoAcidente ?risco .
}
ORDER BY ?pais ?nome
"""

print("=== 1. SERPENTES PEÇONHENTAS (INFERIDAS POR HIERARQUIA) ===")
for row in g.query(q1):
    print(f"- {row.nome} - ({row.cientifico}) | País: {row.pais} | Risco: {row.risco}/5")

# ------------------------------------------------------------------------------
# Consulta 2: Propriedade Inversa (owl:inverseOf)
# No .ttl só foi escrito `habitaBioma`, mas consultamos `biomaHabitadoPor`.
# ------------------------------------------------------------------------------
q2 = PREFIXOS + """
SELECT ?nome ?cientifico
WHERE {
    cobra:Caatinga cobra:biomaHabitadoPor ?s .
    ?s cobra:nomePopular ?nome ;
       cobra:nomeCientifico ?cientifico .
}
ORDER BY ?nome
"""

print("\n=== 2. SERPENTES NA CAATINGA (VIA PROPRIEDADE INVERSA) ===")
for row in g.query(q2):
    print(f"- {row.nome} ({row.cientifico})")

# ------------------------------------------------------------------------------
# Consulta 3: Propriedade Simétrica (owl:SymmetricProperty)
# No .ttl só foi escrito `JararacaDaCaatinga eSimpatricaCom Cascavel`,
# mas a simetria deduz o caminho inverso.
# ------------------------------------------------------------------------------
q3 = PREFIXOS + """
SELECT ?amigaNome ?amigaCientifico
WHERE {
    cobra:Cascavel cobra:eSimpatricaCom ?amiga .
    ?amiga cobra:nomePopular ?amigaNome ;
           cobra:nomeCientifico ?amigaCientifico .
}
"""

print("\n=== 3. SIMPÁTRICAS COM A CASCAVEL (VIA SIMETRIA OWL) ===")
for row in g.query(q3):
    print(f"- {row.amigaNome} ({row.amigaCientifico})")

# ------------------------------------------------------------------------------
# Consulta 4: Filtro por País fora do Brasil e Bioma Florestal (Inferido)
# ------------------------------------------------------------------------------
q4 = PREFIXOS + """
SELECT ?nome ?pais ?bioma
WHERE {
    ?s a cobra:Serpente ;
       cobra:nomePopular ?nome ;
       cobra:paisOrigem ?pais ;
       cobra:habitaBioma ?bioma .
    ?bioma a cobra:BiomaFlorestal .
    FILTER(?pais != "Brasil")
}
ORDER BY ?pais ?nome
"""

print("\n=== 4. SERPENTES DE BIOMAS FLORESTAIS FORA DO BRASIL ===")
for row in g.query(q4):
    print(f"- {row.nome} | País: {row.pais} | Bioma: {row.bioma.split('#')[-1]}")