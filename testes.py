import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
import rdflib
import owlrl

# 1. Configuração da API
caminho_env = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=caminho_env)
cliente = genai.Client()
MODELO = "gemini-3.5-flash-lite"

# 2. Carregar ontologia e rodar raciocinador OWL-RL
g = rdflib.Graph()
g.parse(Path(__file__).parent / "OntoSerpentes.ttl", format="turtle")
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)

def curto(uri):
    return str(uri).split("#")[-1]

# 3. Passo 1 do GraphRAG: LLM identifica a entidade na pergunta
def extrair_entidade(pergunta: str) -> str:
    prompt = f"""
    Extraia o nome principal da serpente ou bioma mencionado na pergunta.
    Responda APENAS com JSON: {{"entidade": "Nome"}}
    Pergunta: "{pergunta}"
    """
    resp = cliente.models.generate_content(
        model=MODELO,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    return json.loads(resp.text).get("entidade", "")

# 4. Passo 2 do GraphRAG: Recuperar o subgrafo (1 salto) da âncora
def buscar_subgrafo(entidade: str) -> str:
    triplas = []
    alvo = entidade.lower()
    for s, p, o in g:
        s_nome, p_nome, o_nome = curto(s), curto(p), curto(o)
        # Ignora metadados internos do OWL/RDFS
        if str(s).startswith("http://www.w3.org/") or str(o).startswith("http://www.w3.org/"):
            continue
        if alvo in s_nome.lower() or alvo in o_nome.lower():
            triplas.append(f"({s_nome}) -[{p_nome}]-> ({o_nome})")
    return "\n".join(sorted(set(triplas)))

# 5. Passo 3 do GraphRAG: LLM responde usando APENAS o subgrafo
def perguntar_ao_grafo(pergunta: str):
    entidade = extrair_entidade(pergunta)
    print(f"1. Entidade identificada: {entidade}")

    subgrafo = buscar_subgrafo(entidade)
    print(f"2. Subgrafo recuperado:\n{subgrafo}\n")

    regras = """
    Responda à pergunta usando SOMENTE as triplas do contexto abaixo.
    Não use conhecimento externo. Cite as relações usadas na resposta.
    """
    prompt_final = f"CONTEXTO:\n{subgrafo}\n\nPERGUNTA: {pergunta}"

    resposta = cliente.models.generate_content(
        model=MODELO,
        contents=prompt_final,
        config=types.GenerateContentConfig(system_instruction=regras)
    )
    print(f"3. Resposta final:\n{resposta.text}")

if __name__ == "__main__":
    # Teste com uma pergunta que exige a inferência OWL (SerpentePeconhenta)
    perguntar_ao_grafo("A Cascavel é peçonhenta? ela tem serpentes simpatricas? quantas simpátricas ela tem?")