# 🐍 Konda — Assistente Especialista em Serpentes via GraphRAG

> Sistema Baseado em Conhecimento (SBC) que integra raciocínio simbólico em **OWL-RL** e **SPARQL** com **Modelos de Linguagem (Gemini)** para responder perguntas sobre serpentes das Américas.

---

## 🔗 Links da Apresentação

- 📄 **Relatório Técnico:** [Acessar Relatório Completo](INSERIR_LINK_DO_RELATORIO)
- 🎥 **Demonstração em Vídeo:** [Assistir Demonstração](https://youtu.be/cVdkFoU9Ce0?si=RxGYg-zcE-vJ3vHs)

---

## 🎯 Por que este tema?

O Brasil e o continente americano abrigam uma enorme diversidade de serpentes, incluindo espécies de importância médica (como cascavéis, jararacas e corais-verdadeiras) e espécies inofensivas que frequentemente sofrem com desinformação.

- **Problema com LLMs puros:** Modelos de linguagem tradicionais podem misturar características taxonômicas, confundir tipos de dentição ou alucinar informações sobre biomas e peçonha.
- **Solução proposta:** Construir uma base de conhecimento formal e auditável sobre ofídios americanos e acoplá-la a um LLM apenas para compreensão da pergunta e síntese da resposta final, tornando o aprendizado mais seguro, lúdico e confiável.

---

## 📚 Fontes de Conhecimento da Ontologia

- **[Manual de Serpentes da Caatinga (LabHerpeto/UFRN)](http://labherpeto.cb.ufrn.br/pdf/manual.pdf):** Dados morfológicos, ecológicos e de importância médica das espécies nordestinas.
- **[iNaturalist](https://www.inaturalist.org/):** Referência para classificação taxonômica (Família, Gênero e Espécie) e ocorrência geográfica nas Américas.
- **[National Geographic Brasil — Cobras: tudo sobre esses répteis](https://www.nationalgeographicbrasil.com/animais/cobras) & Cobras e Lagartos (Editora Europa):** Apoio na curadoria de curiosidades e características gerais dos répteis.

---

## 🧠 Arquitetura e Decisões de Modelagem

O **Konda** combina duas abordagens complementares da Inteligência Artificial (neuro-simbólica):

| Camada | Tecnologia | Por que escolhemos? |
| :--- | :--- | :--- |
| **Representação e Inferência** | **RDF / RDFS / OWL-RL** | Permite formalizar hierarquias taxonômicas, tipos de dentição, biomas e relações simétricas/inversas (ex.: `eSimpatricaCom`), materializando conhecimento implícito (como classificar automaticamente `Peconhenta` ou `NaoPeconhenta`) antes mesmo da consulta. |
| **Recuperação e Ancoragem** | **GraphRAG (SPARQL + Gemini)** | Em vez de buscar trechos soltos por similaridade vetorial, o sistema extrai entidades da pergunta em JSON, consulta a vizinhança direta (*1-hop*) no grafo via **SPARQL** e obriga o **Gemini** a responder **exclusivamente** com base nas triplas recuperadas. |

---

## 🐍 Base de Conhecimento (`OntoSerpentes.ttl`)

### Relações e Atributos Modelados

| Tipo | Propriedade | Descrição / Axioma OWL |
| :--- | :--- | :--- |
| **Relação (`ObjectProperty`)** | `habitaBioma` / `biomaHabitadoPor` | Liga a serpente ao bioma (`BiomaFlorestal` ou `BiomaCampestre`), com relação inversa (`owl:inverseOf`). |
| **Relação (`ObjectProperty`)** | `possuiDenticao` | Associa a espécie ao tipo de dentição (`Solenoglifa`, `Proteroglifa`, `Opistoglifa` ou `Aglifa`). |
| **Relação (`ObjectProperty`)** | `eSimpatricaCom` | Indica espécies que compartilham o mesmo ecossistema (`owl:SymmetricProperty`). |
| **Relação (`ObjectProperty`)** | `temParenteProximo` | Indica proximidade taxonômica/evolutiva entre serpentes (`owl:SymmetricProperty`). |
| **Atributo (`DatatypeProperty`)** | `nomeCientifico` / `paisOrigem` | Identificação taxonômica única e país de origem (`owl:FunctionalProperty`, `xsd:string`). |
| **Atributo (`DatatypeProperty`)** | `nomePopular` / `alimentacao` | Nomes comuns da espécie e hábitos alimentares (`xsd:string`). |
| **Atributo (`DatatypeProperty`)** | `comprimentoMedioMetros` | Tamanho médio adulto em metros (`xsd:decimal`). |
| **Atributo (`DatatypeProperty`)** | `eNoturna` / `nivelRiscoAcidente` | Hábito noturno (`xsd:boolean`) e escala de risco ofídico de 1 a 5 (`xsd:integer`). |

### Espécies Instanciadas (28 Serpentes)

| Classificação (Inferida) | Família | Nome Popular | Nome Científico | País | Dentição | Bioma(s) | Risco |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **Peçonhenta** | `Viperidae` | Jararaca-da-Caatinga | *Bothrops erythromelas* | Brasil | Solenóglifa | Caatinga | 5 |
| **Peçonhenta** | `Viperidae` | Jararaca | *Bothrops jararaca* | Brasil | Solenóglifa | Mata Atlântica | 5 |
| **Peçonhenta** | `Viperidae` | Cascavel | *Crotalus durissus* | Brasil | Solenóglifa | Caatinga, Cerrado | 5 |
| **Peçonhenta** | `Viperidae` | Surucucu-pico-de-jaca | *Lachesis muta* | Brasil | Solenóglifa | Amazônia, Mata Atlântica | 5 |
| **Peçonhenta** | `Viperidae` | Terciopelo | *Bothrops asper* | Costa Rica | Solenóglifa | Floresta Tropical | 5 |
| **Peçonhenta** | `Viperidae` | Serpente Saltadora | *Metlapilcoatlus nummifer* | México | Solenóglifa | Floresta Tropical | 3 |
| **Peçonhenta** | `Viperidae` | Cobra-de-pestana | *Bothriechis schlegelii* | Colômbia | Solenóglifa | Floresta Tropical | 4 |
| **Peçonhenta** | `Viperidae` | Surucucu Centro-Americano | *Lachesis stenophrys* | Costa Rica | Solenóglifa | Floresta Tropical | 5 |
| **Peçonhenta** | `Viperidae` | Cascavel-de-cauda-preta | *Crotalus molossus* | México | Solenóglifa | Arbustos Secos, Floresta Temperada | 4 |
| **Peçonhenta** | `Viperidae` | Boca-de-algodão | *Agkistrodon piscivorus* | Estados Unidos | Solenóglifa | Floresta Temperada, Arbustos Secos | 4 |
| **Peçonhenta** | `Viperidae` | Cascavel-anã | *Crotalus concolor* | Estados Unidos | Solenóglifa | Arbustos Secos | 4 |
| **Peçonhenta** | `Elapidae` | Coral-verdadeira | *Micrurus ibiboboca* | Brasil | Proteróglifa | Caatinga, Mata Atlântica | 4 |
| **Peçonhenta** | `Elapidae` | Coral-amazônica | *Micrurus lemniscatus* | Brasil | Proteróglifa | Amazônia | 4 |
| **Peçonhenta** | `Elapidae` | Coral Centro-Americana | *Micrurus nigrocinctus* | Costa Rica | Proteróglifa | Floresta Tropical | 4 |
| **Não Peçonhenta** | `Boidae` | Jiboia | *Boa constrictor* | Brasil | Áglifa | Caatinga, Cerrado, Amazônia | 1 |
| **Não Peçonhenta** | `Boidae` | Sucuri-verde | *Eunectes murinus* | Brasil | Áglifa | Amazônia, Pantanal | 2 |
| **Não Peçonhenta** | `Boidae` | Sucuri-amarela | *Eunectes notaeus* | Brasil | Áglifa | Pantanal | 2 |
| **Não Peçonhenta** | `Boidae` | Cobra-papagaio | *Corallus caninus* | Brasil | Áglifa | Amazônia | 1 |
| **Não Peçonhenta** | `Boidae` | Salamanta | *Epicrates cenchria* | Brasil | Áglifa | Amazônia | 1 |
| **Não Peçonhenta** | `Colubridae` | Falsa-coral | *Oxyrhopus trigeminus* | Brasil | Opistóglifa | Caatinga, Cerrado | 1 |
| **Não Peçonhenta** | `Colubridae` | Cobra-cipó-verde | *Philodryas olfersii* | Brasil | Opistóglifa | Caatinga, Cerrado, Mata Atlântica | 2 |
| **Não Peçonhenta** | `Colubridae` | Corre-campo | *Philodryas nattereri* | Brasil | Opistóglifa | Caatinga, Cerrado | 2 |
| **Não Peçonhenta** | `Colubridae` | Caninana | *Spilotes pullatus* | Brasil | Áglifa | Mata Atlântica, Cerrado | 1 |
| **Não Peçonhenta** | `Colubridae` | Cobra-cipó | *Chironius carinatus* | Brasil | Áglifa | Mata Atlântica, Amazônia | 1 |
| **Não Peçonhenta** | `Colubridae` | Mussurana | *Pseudoboa nigra* | Brasil | Opistóglifa | Cerrado, Caatinga | 1 |
| **Não Peçonhenta** | `Colubridae` | Cobra-verde-de-jardim | *Erythrolamprus reginae* | Brasil | Opistóglifa | Amazônia, Mata Atlântica | 1 |
| **Não Peçonhenta** | `Colubridae` | Boipeva / Falsa-Jararaca | *Xenodon merremii* | Brasil | Opistóglifa | Cerrado, Caatinga, Mata Atlântica | 1 |
| **Não Peçonhenta** | `Aniliidae` | Cobra-cega | *Anilius scytale* | Brasil | Áglifa | Amazônia | 1 |

---

## 📁 Estrutura do Projeto

```text
konda/
├── src/
│   ├── grafo.py              # Carrega a ontologia Turtle, executa o fecho dedutivo OWL-RL e realiza consultas SPARQL (1-hop).
│   └── llm_GraphRag.py       # Orquestra as chamadas ao Gemini (extração de entidades em JSON e geração ancorada com cadeia de raciocínio).
├── OntoSerpentes.ttl         # Base de conhecimento formal (T-Box e A-Box) modelada em RDF/OWL sobre serpentes das Américas.
├── TelaInicial.py            # Interface conversacional em Streamlit com cache do grafo e painéis expansíveis de explicabilidade.
├── requirements.txt          # Lista de dependências e versões utilizadas no ambiente Python.
└── .env.example              # Modelo de configuração da chave de API (GEMINI_API_KEY).
```

---

## 🔄 Fluxo do Pipeline

<p align="center">
  <img src="imagens/pipeline_execution.png" alt="Pipeline de Arquitetura do Sistema Konda" width="850">
</p>

---

## 🛠️ Ferramentas e Tecnologias Utilizadas

- **Python 3.10+:** Linguagem base para integração entre o motor simbólico, o LLM e a interface.
- **RDFLib (`v. 7.6.0`):** Manipulação do grafo RDF em memória, leitura de arquivos `.ttl` e execução de queries **SPARQL**.
- **OWL-RL (`v. 7.6.2`):** Motor de inferência (`DeductiveClosure`) responsável pela expansão automática das regras lógicas da ontologia.
- **Google GenAI SDK (`v. 3.9.0`):** Integração com o modelo **Gemini** para extração semântica estruturada (JSON) e síntese textual restrita ao subgrafo.
- **Streamlit (`v. 1.68.0`):** Interface web interativa com exibição transparente do **Subgrafo Extraído** e da **Cadeia de Raciocínio** a cada resposta.
- **Python-dotenv (`v. 1.2.4`):** Carregamento seguro das variáveis de ambiente.

---

## 🚀 Como Executar o Projeto

### 1. Clonar o repositório
```bash
git clone [https://github.com/ArthurRicartte/Konda.git](https://github.com/ArthurRicartte/Konda.git)
cd Konda
```

### 2. Criar e ativar o ambiente virtual (`venv`)
- **Windows:**
  ```bash
  python -m venv .venv
  .venv\Scripts\activate
  ```
- **Linux / macOS:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 3. Instalar as dependências
```bash
pip install -r requirements.txt
```

### 4. Obter e configurar a chave da API do Gemini
1. Acesse o [Google AI Studio](https://aistudio.google.com/apikey) e faça login com sua conta Google.
2. Clique em **"Create API key"** (Criar chave de API) e copie o código gerado.
3. Na raiz do projeto, crie uma pasta chamada `chave_api` e, dentro dela, um arquivo `.env` com o seguinte conteúdo:
```env
GEMINI_API_KEY="sua_chave_aqui"
```

> **Nota sobre o modelo de IA:** Qualquer chave gerada no Google AI Studio (incluindo a camada gratuita)
> já dá acesso aos modelos padrão na nuvem, como o `gemini-3.5-flash-lite` configurado no projeto.
> Você só precisará alterar a constante `MODELO` em `src/llm_GraphRag.py` caso deseje:
> 1. Testar outro modelo da família Gemini por conta própria (por exemplo, `gemini-2.5-pro`).
> 2. Atualizar o nome caso o Google descontinue a versão atual no futuro (erro `404 Not Found` na API).
>
> Fora esses casos, basta configurar sua própria `GEMINI_API_KEY` no arquivo `.env` e executar o sistema normalmente.

### 5. Iniciar a aplicação
```bash
streamlit run TelaInicial.py
```
> *Caso o comando `streamlit` não seja reconhecido diretamente, execute:* `python -m streamlit run TelaInicial.py`
