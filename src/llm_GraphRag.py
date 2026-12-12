import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.grafo import carregar_ontologia, extrair_subgrafo

# Carrega a chave GEMINI_API_KEY do arquivo .env na raiz do projeto
load_dotenv(dotenv_path="chave_api/.env")

cliente = genai.Client()
MODELO = "gemini-3.5-flash-lite"

def identificar_entidades(pergunta: str) -> list[str]:
    #Passo 1 do GraphRAG: extrai os termos-chave da pergunta em JSON.
    prompt = f"""
        Extraia da pergunta abaixo os nomes de serpentes (popular ou científico),
        famílias, biomas, países ou tipos de dentição mencionados.
        Responda APENAS com um JSON válido no formato: {{"entidades": ["termo1", "termo2"]}}
        Retorne os termos no singular e sem acentos (ex: "peconhenta", "jararaca").

        Mapeie expressões populares, regionais ou sinônimos para os termos oficiais da base:
        - Biomas:
        * "sertão", "sertão brasileiro", "sertão nordestino", "semiárido", "mata branca" -> "caatinga"
        * "savana brasileira", "planalto central", "campos gerais" -> "cerrado"
        * "floresta amazônica", "selva amazônica", "floresta tropical" -> "florestaAmazonica"
        * "mata atlântica", "floresta costeira" -> "mataAtlantica"
        * "pampas", "campos sulinos", "pradarias" -> "pampa"
        * "planície alagada", "brejo", "pântano" -> "pantanal"
        * "deserto", "vegetação árida", "arbustos" -> "arbustosSecos"
        - Toxicidade e Perigo:
        * "venenosa", "peçonhenta", "tóxica", "mortal", "perigosa" -> "peconhenta"
        * "não venenosa", "sem veneno", "inofensiva", "constritora" -> "naoPeconhenta"
        - Dentição (Presas):
        * "presa retrátil", "presa dobrável", "presas na frente grandes", "inoculadora retrátil" -> "solenoglifa"
        * "presa fixa", "presas pequenas na frente", "neurotóxica" -> "proteroglifa"
        * "presa traseira", "dentes no fundo da boca" -> "opistoglifa"
        * "sem presas", "sem dente inoculador", "dentição lisa" -> "aglifa"
        - Serpentes (Nomes populares / apelidos):
        * "boipeva", "falsa-jararaca", "achatadeira" -> "falsaJararaca"
        * "pico-de-jaca", "surucucu-pico-de-jaca", "surucutinga" -> "surucucu"
        * "coral", "cobra-coral", "ibiboboca" -> "coralVerdadeira"
        * "jararaca-do-nordeste", "jararaca-seca" -> "jararacaDaCaatinga"
        * "cobra-cipó", "bicuda" -> "cobraCipoVerde"
        * "muçurana", "cobra-preta", "limpa-campo" -> "mussurana"
        - Famílias e Locais:
        * "viperídeos", "víboras" -> "viperidae"
        * "elapídeos", "corais verdadeiras" -> "elapidae"
        * "boídeos", "jiboias e sucuris" -> "boidae"
        * "colubrídeos" -> "colubridae"
        * "eua", "usa", "américa do norte", "norte-americana" -> "estados unidos"

        Pergunta: "{pergunta}"
        """
    #Passo 2: devolvendo entidades
    resposta = cliente.models.generate_content(
        model=MODELO,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    try:
        dados = json.loads(resposta.text)
        return dados.get("entidades", [])
    except Exception:
        return []


def consultar_konda(grafo, pergunta: str) -> tuple[str, str, list[str]]:
    """
    Executa o pipeline completo do GraphRAG:
    1. Extrai entidades da pergunta via LLM
    2. Recupera o subgrafo relevante (triplas factuais + inferidas via OWL-RL)
    3. Gera a resposta ancorada exclusivamente nas triplas recuperadas
    """
    entidades = identificar_entidades(pergunta)
    subgrafo = extrair_subgrafo(grafo, entidades)

    #Caso não encontre nada:
    if not subgrafo:
        return (
            "Desculpa, não identifiquei entidades para responder sua pergunta",
            "",
            entidades
        )

    #Propmt de regras do sistema, server para modelar a resposta do usuário
    regras_sistema = """
    Você é o Konda, um sistema especialista em serpentes fundamentado em uma ontologia OWL.
    Responda à pergunta do usuário utilizando EXCLUSIVAMENTE as triplas do contexto fornecido.
    - Nunca utilize conhecimento externo além do que está nas triplas.
    - Se algum dado solicitado não estiver no contexto, informe claramente que a base não possui essa informação.
    - Após concluir a resposta principal, escreva exatamente a linha ---RACIOCINIO--- e, abaixo dela, liste apenas as triplas exatas do contexto que sustentam sua conclusão.
    - Após concluir a resposta principal, escreva exatamente a linha ---RACIOCINIO--- e, abaixo dela, liste apenas as triplas exatas do contexto que sustentam sua conclusão, colocando estritamente UMA tripla por linha.
    """

    prompt_usuario = f"""
    CONTEXTO (Subgrafo extraído da ontologia):
    {subgrafo}

    PERGUNTA DO USUÁRIO:
    {pergunta}
    """

    resposta = cliente.models.generate_content(
        model=MODELO,
        contents=prompt_usuario,
        config=types.GenerateContentConfig(system_instruction=regras_sistema)
    )

    '''
    Retorno da função:
    Resposta da llm
    Subgrafo montado e recuperado de acordo com o contexto da pergunta
    Todas as entidades que o sistema captou
    '''
    return resposta.text, subgrafo, entidades

