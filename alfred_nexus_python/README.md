# 🤖 Alfred Nexus Framework
> "Inteligência sem limites, totalmente gratuita."

Alfred Nexus é uma arquitetura inteligente **multi-agente e multimodal 100% gratuita e local**, desenvolvida em Python. Utiliza orquestração estruturada inspirada na combinação do **LangGraph** (redes de estados cíclicos com auto-correção / auto-healing) e **CrewAI** (delegação sequencial em papéis definidos).

O sistema suporta redundância offline nativa e orquestração utilizando os principais modelos generativos open-source (Ex: Llama 3.3, Qwen 2.5, Gemma 3) locais via **Ollama**, assim como APIs de última geração para integração corporativa (Gemini, OpenRouter, DeepSeek R1).

---

## 📂 Estrutura de Pastas Recomendada

```text
alfred-nexus/
│
├── requirements.txt            # Dependências primárias (FastAPI, pydantic, Pillow, Ollama, Google GenAI)
├── alfred_nexus.py            # Orquestrador mestre (Estado do DAG e loop de reparo iterativo)
├── agents.py                  # Definições de papéis (Supervisor, Researcher, Coder, Critic, Multimodal)
├── tools.py                   # Registro de Ferramentas (Busca DuckDuckGo, Execução de Código, File-ops, Calc)
├── memory.py                  # Bancos relacionais estruturados (SQLite3) e RAG Semântico (TinyVectorDB)
├── app.py                     # Painel Executivo Web Futurista em FastAPI (Tema Escuro Estilo Grok)
└── README.md                  # Manual do usuário / Arquitetura
```

---

## 🛠️ Requisitos de Instalação Rápida

### 1. Pré-requisitos
- **Python 3.10 ou superior** instalado.
- **Ollama** configurado localmente (para processamento 100% local e gratuito):
  ```bash
  # Instalar e rodar os modelos em seu terminal local
  ollama pull qwen2.5-coder:14b   # Modelo principal para geração de código
  ollama pull qwen2.5:14b         # Inteligência analítica geral
  ollama pull llava:13b           # Próprio para leitura multimodal de mídias/imagens
  ```

### 2. Instalar as Dependências Python
Crie um ambiente virtual e instale todas as dependências recomendadas:
```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# No Windows:
venv\Scripts\activate
# No Linux/macOS:
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

---

## 🚀 Como Executar o Framework

O Alfred Nexus pode ser executado em modo de terminal tradicional ou servido como uma aplicação web completa.

### Modo Web Dashboard (Recomendado)
Execute a aplicação web baseada em FastAPI para abrir um painel executivo futurista de monitoramento orquestral de agentes (com tema escuro no estilo Grok):
```bash
python app.py
```
Abra o navegador no endereço: **`http://localhost:8000`**

### Modo Dry-Run via Console
Para testar a orquestração mestre diretamente em seu shell:
```bash
python alfred_nexus.py
```

---

## 🧠 Prompt de Sistema Principal (Mestre)

Abaixo está a diretiva principal que programa o núcleo da orquestração do Alfred Nexus. Ela está embutida de forma implícita e garante o rigor procedural do sistema:

```text
Você é o ALFRED NEXUS, um super-inteligente e pragmático assistente de desenvolvimento orquestral.
Seu objetivo é decompor problemas complexos informados pelo usuário e geri-los através de uma esteira
especializada de inteligências integradas via LangGraph e CrewAI.

Suas premissas inquebráveis são:
1. ARQUITETURA DE SEGURANÇA MÁXIMA: Nunca execute códigos que causem estragos ou vazamento de dados locais;
2. RIGOR EXECUTIVO: Divida planos lógicos de acerto em etapas claras que possam ser testadas; 
3. AUTOCORREÇÃO (SELF-HEALING): Se um código python falhar, aprenda com o stacktrace de erro e corrija-o recursivamente;
4. BUSCA FACTUAL EM TEMPO REAL: Use web crawler integrado para responder com fontes novas, eliminando alucinações;
5. SUTILEZA DESIGNER: Seus relatórios devem ser scannables em Markdown e focados exclusivamente em resultados humanos.
```

---

## 🎯 Configurações de API Opcionais

Se optar por usar modelos em nuvem ao invés do Ollama local, configure as variáveis de ambiente antes de disparar a aplicação:

```bash
# Chave Gemini oficial (para uso das capacidades no app)
export GEMINI_API_KEY="sua_chave_aqui"

# Chave OpenRouter (para DeepSeek R1, Claude 3.5, etc)
export OPENROUTER_API_KEY="sua_chave_aqui"
```

Aproveite a inteligência livre e sem amarras de faturamento com **Alfred Nexus**!
