import streamlit as st
from src.grafo import carregar_ontologia
from src.llm_GraphRag import consultar_konda

st.set_page_config(
    page_title="Konda - Especialista em Serpentes",
    page_icon="🐍",
    layout="centered"
)

st.title("🐍 Konda")
st.caption("Sistema Especialista em Serpentes do Continente Americano (OWL + GraphRAG)")


# Carrega e executa a inferência OWL-RL apenas UMA vez na inicialização
@st.cache_resource
def inicializar_grafo():
    return carregar_ontologia()


with st.spinner("Carregando ontologia e executando inferência OWL-RL..."):
    grafo = inicializar_grafo()

# Barra lateral com informações úteis e exemplos de perguntas
with st.sidebar:
    st.header("Sobre o Sistema")
    st.write(f"**Triplas no grafo (com inferência):** {len(grafo)}")
    st.divider()
    st.subheader("Exemplos de perguntas")
    st.markdown(
        "- Quais serpentes peçonhentas vivem no Brasil?\n"
        "- A Cascavel é peçonhenta? Quais são seus parentes próximos?\n"
        "- Quais cobras habitam a Caatinga?\n"
        "- A Jiboia possui dentição solenóglifa?"
    )
    if st.button("Limpar conversa"):
        st.session_state.mensagens = []
        st.rerun()

# Inicializa o histórico do chat
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

# Esconde a cadeia de raciocínio e só mostra se o usuário clicar
def exibir_resposta_konda(texto_resposta: str, subgrafo: str, entidades: list[str]):
    # Separa a resposta principal da cadeia de raciocínio
    if "---RACIOCINIO---" in texto_resposta:
        resposta_limpa, raciocinio = texto_resposta.split("---RACIOCINIO---", 1)
    else:
        resposta_limpa, raciocinio = texto_resposta, ""

    st.markdown(resposta_limpa.strip())

    if raciocinio.strip():
        raciocinio_formatado = raciocinio.strip().replace(") (", ")\n(")
        with st.expander("🧠 Ver Cadeia de Raciocínio (Triplas utilizadas)"):
            st.code(raciocinio_formatado, language="text")

    if subgrafo:
        with st.expander("🔍 Ver entidades e subgrafo extraído (Evidência OWL)"):
            st.write(f"**Entidades identificadas:** `{entidades}`")
            st.code(subgrafo, language="text")


# Renderiza as mensagens anteriores
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            exibir_resposta_konda(
                msg["content"],
                msg.get("subgrafo", ""),
                msg.get("entidades", [])
            )
        else:
            st.markdown(msg["content"])

# Caixa de entrada de pergunta do usuário
if pergunta := st.chat_input("Pergunte algo sobre serpentes, biomas ou dentição..."):
    # Exibe a pergunta do usuário
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    # Consulta o pipeline GraphRAG e exibe a resposta
    with st.chat_message("assistant"):
        with st.spinner("Consultando ontologia e gerando resposta..."):
            resposta, subgrafo, entidades = consultar_konda(grafo, pergunta)

        exibir_resposta_konda(resposta, subgrafo, entidades)

    st.session_state.mensagens.append({
        "role": "assistant",
        "content": resposta,
        "subgrafo": subgrafo,
        "entidades": entidades
    })