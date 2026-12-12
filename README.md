# Konda
Projeto final da disciplina de Sistemas baseados em conhecimento

## 🚀 Como Executar o Projeto

### 1. Clonar o repositório
```bash
git clone [https://github.com/ArthurRicartte/Konda.git](https://github.com/ArthurRicartte/Konda.git)
cd Konda
```

### 2. Criar e ativar o ambiente virtual (`venv`)
* **Windows:**
  ```bash
  python -m venv .venv
  .venv\Scripts\activate
  ```
* **Linux / macOS:**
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

### 5. Iniciar a aplicação
```bash
streamlit run TelaInicial.py
```
> *Caso o comando `streamlit` não seja reconhecido diretamente, execute:* `python -m streamlit run TelaInicial.py`
