# -*- coding: utf-8 -*-
"""
Alfred Nexus - Web Interface App
FastAPI-driven dashboard featuring a premium Grok-style dark-mode interface.
Provides live interactive simulations of the Supervisor, Researcher, Coder, Critic, Memory, and Multimodal pipelines,
with real-time state visualization.
"""

import os
import json
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from alfred_nexus import AlfredNexusFramework

app = FastAPI(title="Alfred Nexus - Dashboard do Futuro")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Shared Nexus instance for server execution
nexus = AlfredNexusFramework(provider="ollama")

@app.post("/api/run-orchestrator")
async def run_orchestrator(payload: Request):
    data = await payload.json()
    prompt = data.get("prompt", "")
    session_id = data.get("session_id", "")
    img_b64 = data.get("image", None)
    
    # Read custom LLM configurations if passed
    provider = data.get("provider", "ollama")
    
    executor = AlfredNexusFramework(provider=provider)
    
    history_events = []
    # Collect pipeline actions to return in a clean payload sequence
    for update in executor.run(prompt, session_id=session_id, img_b64=img_b64):
        history_events.append(update)
        
    return JSONResponse(content={
        "success": True,
        "logs": history_events
    })

@app.get("/api/sessions")
async def get_sessions():
    sessions = nexus.memory.sql_db.list_sessions()
    return JSONResponse(content={"sessions": sessions})

@app.get("/api/session-logs/{session_id}")
async def get_session_logs(session_id: str):
    logs = nexus.memory.sql_db.get_agent_logs(session_id)
    return JSONResponse(content={"logs": logs})

# Embedded premium Grok style GUI
@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    # Read the file contents of the python files dynamically to show in the code explorer
    def read_code_or_empty(filename: str):
        path = os.path.join(os.path.dirname(__file__), filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        return f"# Arquivo {filename} não pôde ser lido localmente."

    requirements_code = read_code_or_empty("requirements.txt")
    agents_code = read_code_or_empty("agents.py")
    tools_code = read_code_or_empty("tools.py")
    memory_code = read_code_or_empty("memory.py")
    nexus_code = read_code_or_empty("alfred_nexus.py")
    app_code = read_code_or_empty("app.py")

    html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Alfred Nexus - Inteligência sem limites, totalmente gratuita.</title>
    <!-- TailwindCSS CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Lucide Icons -->
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
        
        body {{
            font-family: 'Inter', sans-serif;
            background-color: #000000;
            color: #ffffff;
        }}
        .font-mono {{
            font-family: 'JetBrains Mono', monospace;
        }}
        .border-grok {{
            border-color: #262626;
        }}
        .accent-cyan {{
            color: #00DDFF;
        }}
        .bg-grok-card {{
            background-color: #0B0B0C;
        }}
        .glowing-cyan {{
            box-shadow: 0 0 15px rgba(0, 221, 255, 0.15);
        }}
        .glowing-border-active {{
            border-color: #00DDFF !important;
            box-shadow: 0 0 10px rgba(0, 221, 255, 0.3);
        }}
        /* Styling Scrollbar */
        ::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: #000000;
        }}
        ::-webkit-scrollbar-thumb {{
            background: #222222;
            border-radius: 4px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: #00DDFF;
        }}
    </style>
</head>
<body class="min-h-screen flex flex-col justify-between">
    
    <!-- Header -->
    <header class="border-b border-grok bg-black px-6 py-4 flex items-center justify-between sticky top-0 z-50">
        <div class="flex items-center space-x-3">
            <div class="h-10 w-10 rounded-lg bg-gradient-to-tr from-black to-[#00DDFF] p-[1.5px] glowing-cyan">
                <div class="h-full w-full rounded-[7px] bg-black flex items-center justify-center">
                    <span class="font-mono text-xl font-bold accent-cyan">A</span>
                </div>
            </div>
            <div>
                <h1 class="text-lg font-bold tracking-tight text-white flex items-center">
                    Alfred Nexus
                    <span class="ml-2 text-[10px] px-1.5 py-0.5 rounded border border-[#00DDFF]/30 font-mono text-[#00DDFF]">v3.5 Local</span>
                </h1>
                <p class="text-xs text-neutral-400">Inteligência sem limites, totalmente gratuita.</p>
            </div>
        </div>
        
        <div class="flex items-center space-x-4">
            <span class="text-xs text-neutral-400 font-mono hidden md:inline">Ollama & Dev Engines Core Active</span>
            <span class="h-2 w-2 rounded-full bg-[#00DDFF] animate-pulse"></span>
        </div>
    </header>

    <!-- Main Section -->
    <main class="flex-1 max-w-7xl w-full mx-auto p-4 md:p-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        <!-- Left panel Grid - Controller & Visualizer -->
        <div class="lg:col-span-7 flex flex-col space-y-6">
            
            <!-- Executive Input Panel -->
            <div class="bg-grok-card border border-grok rounded-xl p-5 glowing-cyan space-y-4">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-2">
                        <i data-lucide="play" class="text-[#00DDFF] h-4 w-4"></i>
                        <h2 class="text-sm font-semibold uppercase tracking-wider text-neutral-300">Painel de Orquestração</h2>
                    </div>
                    <select id="providerSelect" class="bg-black border border-grok text-xs text-white rounded px-2.5 py-1.5 focus:outline-none focus:border-[#00DDFF] font-mono">
                        <option value="ollama">Ollama (100% Local)</option>
                        <option value="gemini">Google GenAI API</option>
                        <option value="deepseek">DeepSeek AI Cloud</option>
                    </select>
                </div>
                
                <div class="space-y-2">
                    <textarea id="promptInput" rows="3" placeholder="Insira seu objetivo técnico aqui... (EX: 'Analise as tendências de Big Data de 2026 e monte uma regressão linear para prever vendas')" 
                              class="w-full bg-black border border-grok rounded-lg p-3 text-sm text-white placeholder-neutral-500 focus:outline-none focus:border-[#00DDFF] focus:ring-1 focus:ring-[#00DDFF] transition-all"></textarea>
                </div>

                <div class="flex items-center justify-between pt-1">
                    <div class="flex items-center space-x-3">
                        <label class="cursor-pointer flex items-center space-x-1.5 text-xs text-neutral-400 hover:text-white transition">
                            <i data-lucide="image" class="h-4 w-4"></i>
                            <span>Incluir Imagem (Multimodal)</span>
                            <input type="file" id="mediaUpload" class="hidden" accept="image/*">
                        </label>
                        <span id="fileBadge" class="hidden text-[10px] bg-[#00DDFF]/10 text-[#00DDFF] border border-[#00DDFF]/30 px-2 py-0.5 rounded">Imagem Carregada</span>
                    </div>
                    
                    <button id="runBtn" onclick="triggerAgents()" class="bg-[#00DDFF] text-black font-semibold text-xs px-5 py-2.5 rounded-lg hover:bg-white hover:shadow-[0_0_15px_rgba(255,255,255,0.4)] transition duration-200 flex items-center space-x-2">
                        <span>DISPARAR AGENTES</span>
                        <i data-lucide="arrow-right" class="h-3.5 w-3.5"></i>
                    </button>
                </div>
            </div>

            <!-- Pipeline Graph Visualizer -->
            <div class="bg-grok-card border border-grok rounded-xl p-5 space-y-4">
                <div class="flex items-center space-x-2">
                    <i data-lucide="git-branch" class="text-neutral-400 h-4 w-4"></i>
                    <h2 class="text-sm font-semibold uppercase tracking-wider text-neutral-300">Mapa do Estado Orquestral (LangGraph DAG)</h2>
                </div>
                
                <div class="relative py-4 grid grid-cols-2 md:grid-cols-3 gap-4 border border-grok bg-black/55 rounded-lg p-3">
                    
                    <!-- Supervisor Node -->
                    <div id="node-supervisor" class="border border-grok rounded-lg p-3 bg-black transition-all duration-300 flex flex-col items-center text-center space-y-1">
                        <span class="h-2 w-2 rounded-full bg-neutral-600 status-dot"></span>
                        <h3 class="text-xs font-bold font-mono">Supervisor</h3>
                        <p class="text-[10px] text-neutral-500">Mestre Orquestrador</p>
                    </div>

                    <!-- Multimodal Node -->
                    <div id="node-multimodal" class="border border-grok rounded-lg p-3 bg-black transition-all duration-300 flex flex-col items-center text-center space-y-1">
                        <span class="h-2 w-2 rounded-full bg-neutral-600 status-dot"></span>
                        <h3 class="text-xs font-bold font-mono">Multimodal Agent</h3>
                        <p class="text-[10px] text-neutral-500">Visão & Documento</p>
                    </div>

                    <!-- Researcher Node -->
                    <div id="node-researcher" class="border border-grok rounded-lg p-3 bg-black transition-all duration-300 flex flex-col items-center text-center space-y-1">
                        <span class="h-2 w-2 rounded-full bg-neutral-600 status-dot"></span>
                        <h3 class="text-xs font-bold font-mono">Researcher</h3>
                        <p class="text-[10px] text-neutral-500">DDG Web Crawler</p>
                    </div>

                    <!-- Coder Node -->
                    <div id="node-coder" class="border border-grok rounded-lg p-3 bg-black transition-all duration-300 flex flex-col items-center text-center space-y-1">
                        <span class="h-2 w-2 rounded-full bg-neutral-600 status-dot"></span>
                        <h3 class="text-xs font-bold font-mono">Coder Agent</h3>
                        <p class="text-[10px] text-neutral-500">Auto-Healing Sandbox</p>
                    </div>

                    <!-- Critic Node -->
                    <div id="node-critic" class="border border-grok rounded-lg p-3 bg-black transition-all duration-300 flex flex-col items-center text-center space-y-1">
                        <span class="h-2 w-2 rounded-full bg-neutral-600 status-dot"></span>
                        <h3 class="text-xs font-bold font-mono">Critic/Verifier</h3>
                        <p class="text-[10px] text-neutral-500">Auditoria & Sintaxe</p>
                    </div>

                    <!-- Memory Node -->
                    <div id="node-memory" class="border border-grok rounded-lg p-3 bg-black transition-all duration-300 flex flex-col items-center text-center space-y-1 col-span-1 md:col-span-1">
                        <span class="h-2 w-2 rounded-full bg-neutral-600 status-dot"></span>
                        <h3 class="text-xs font-bold font-mono">Memory Engine</h3>
                        <p class="text-[10px] text-neutral-500">RAG Vector & SQLite</p>
                    </div>
                </div>
            </div>

            <!-- Live Streaming Log Panel -->
            <div class="bg-grok-card border border-grok rounded-xl p-5 flex-1 flex flex-col space-y-2 h-[350px]">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-2">
                        <i data-lucide="terminal" class="text-neutral-400 h-4 w-4"></i>
                        <h2 class="text-sm font-semibold uppercase tracking-wider text-neutral-300">Fluxo de Transmissão dos Agentes (Live Log)</h2>
                    </div>
                    <button onclick="clearConsole()" class="text-xs font-mono text-neutral-500 hover:text-white">LIMPAR</button>
                </div>
                
                <div id="consoleLog" class="flex-1 bg-black rounded-lg border border-grok p-3 font-mono text-xs overflow-y-auto space-y-2 text-neutral-300">
                    <div class="text-[#00DDFF]">[Nexus System]: Pronto para orquestração. Digite seu prompt operacional acima.</div>
                </div>
            </div>
        </div>

        <!-- Right Panel Grid - Code Architecture Explorer -->
        <div class="lg:col-span-5 flex flex-col space-y-6">
            
            <div class="bg-grok-card border border-grok rounded-xl p-5 flex flex-col h-full space-y-4">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-2">
                        <i data-lucide="folder" class="text-[#00DDFF] h-4.5 w-4.5"></i>
                        <h2 class="text-sm font-semibold uppercase tracking-wider text-neutral-300">Código-Fonte Completo</h2>
                    </div>
                    <span class="text-[10px] text-neutral-500 uppercase font-mono tracking-widest">PROJETO PYTHON</span>
                </div>

                <!-- Simple Tab Switcher -->
                <div class="flex flex-wrap gap-1 border-b border-grok pb-2">
                    <button onclick="switchTab('requirements')" id="tab-requirements" class="px-2.5 py-1 text-xs font-mono rounded bg-[#00DDFF]/15 border border-[#00DDFF]/30 text-[#00DDFF]">reqs.txt</button>
                    <button onclick="switchTab('agents')" id="tab-agents" class="px-2.5 py-1 text-xs font-mono rounded border border-grok text-neutral-400">agents.py</button>
                    <button onclick="switchTab('tools')" id="tab-tools" class="px-2.5 py-1 text-xs font-mono rounded border border-grok text-neutral-400">tools.py</button>
                    <button onclick="switchTab('memory')" id="tab-memory" class="px-2.5 py-1 text-xs font-mono rounded border border-grok text-neutral-400">memory.py</button>
                    <button onclick="switchTab('nexus')" id="tab-nexus" class="px-2.5 py-1 text-xs font-mono rounded border border-grok text-neutral-400">core.py</button>
                    <button onclick="switchTab('app')" id="tab-app" class="px-2.5 py-1 text-xs font-mono rounded border border-grok text-neutral-400">app.py</button>
                </div>

                <!-- Code Block Content Area -->
                <div class="flex-1 bg-black rounded-lg border border-grok p-3 font-mono text-xs overflow-auto h-[480px] relative">
                    <button onclick="copyCode()" class="absolute top-2 right-2 bg-neutral-900 border border-grok text-neutral-400 hover:text-white px-2 py-1 rounded text-[10px] hover:border-white transition flex items-center space-x-1">
                        <i data-lucide="copy" class="h-3 w-3"></i>
                        <span>COPIAR</span>
                    </button>
                    <pre><code id="codeArea" class="language-python text-emerald-400">{requirements_code}</code></pre>
                </div>
            </div>
        </div>

    </main>

    <!-- Footer -->
    <footer class="border-t border-grok bg-black py-4 px-6 mt-6 flex flex-col sm:flex-row items-center justify-between text-xs text-neutral-500">
        <p>© 2026 Alfred Nexus Framework. Código aberto licenciado de forma irrestrita sob licença Apache-2.0.</p>
        <p class="mt-2 sm:mt-0 font-mono text-[10px] text-[#00DDFF]/80">"INTEGRATED OFFLINE LOGIC & MULTIMODAL VERIFIER"</p>
    </footer>

    <!-- Interactive JS scripts -->
    <script>
        // Store code mappings
        const codeStore = {{
            requirements: `{requirements_code.replace('`', '\\`').replace('$', '\\$')}`,
            agents: `{agents_code.replace('`', '\\`').replace('$', '\\$')}`,
            tools: `{tools_code.replace('`', '\\`').replace('$', '\\$')}`,
            memory: `{memory_code.replace('`', '\\`').replace('$', '\\$')}`,
            nexus: `{nexus_code.replace('`', '\\`').replace('$', '\\$')}`,
            app: `{app_code.replace('`', '\\`').replace('$', '\\$')}`
        }};

        let activeTab = "requirements";
        
        let fileBase64 = null;

        // Image handler
        document.getElementById("mediaUpload").addEventListener("change", function(e) {{
            const file = e.target.files[0];
            if (file) {{
                const reader = new FileReader();
                reader.onload = function(evt) {{
                    fileBase64 = evt.target.result.split(",")[1];
                    document.getElementById("fileBadge").classList.remove("hidden");
                }};
                reader.readAsDataURL(file);
            }}
        }});

        function switchTab(tabName) {{
            // Deselect old
            document.getElementById(`tab-${{activeTab}}`).className = "px-2.5 py-1 text-xs font-mono rounded border border-grok text-neutral-400";
            
            // Select new
            activeTab = tabName;
            document.getElementById(`tab-${{activeTab}}`).className = "px-2.5 py-1 text-xs font-mono rounded bg-[#00DDFF]/15 border border-[#00DDFF]/30 text-[#00DDFF]";
            
            // Update code area
            document.getElementById("codeArea").textContent = codeStore[tabName];
        }}

        function copyCode() {{
            navigator.clipboard.writeText(codeStore[activeTab]);
            alert("Código copiado com sucesso para a área de transferência!");
        }}

        function clearConsole() {{
            document.getElementById("consoleLog").innerHTML = `<div class="text-[#00DDFF]">[Nexus System]: Log limpo. Pronto para nova instrução.</div>`;
        }}

        function updateNodeUI(step, status) {{
            // Deactivate all first if starting new
            if (step === "inicio") {{
                document.querySelectorAll(".status-dot").forEach(dot => {{
                    dot.className = "h-2 w-2 rounded-full bg-neutral-600 status-dot";
                }});
                document.querySelectorAll("[id^='node-']").forEach(node => {{
                    node.className = "border border-grok rounded-lg p-3 bg-black transition-all duration-300 flex flex-col items-center text-center space-y-1";
                }});
            }}

            const mapping = {{
                "supervisor": "supervisor",
                "supervisor_plano": "supervisor",
                "multimodal": "multimodal",
                "multimodal_completo": "multimodal",
                "researcher": "researcher",
                "researcher_completo": "researcher",
                "coder": "coder",
                "coder_tentativa": "coder",
                "coder_executando": "coder",
                "coder_completo": "coder",
                "critic": "critic",
                "critic_completo": "critic",
                "memory": "memory"
            }};

            const targetKey = mapping[step];
            if (targetKey) {{
                const dotElement = document.querySelector(`#node-${{targetKey}} .status-dot`);
                const containerElement = document.getElementById(`node-${{targetKey}}`);
                if (dotElement && containerElement) {{
                    dotElement.className = "h-2 w-2 rounded-full bg-[#00DDFF] status-dot animate-ping";
                    containerElement.className = "border border-[#00DDFF]/60 rounded-lg p-3 bg-[#00DDFF]/5 glowing-border-active transition-all duration-300 flex flex-col items-center text-center space-y-1";
                }}
            }}
        }}

        async function triggerAgents() {{
            const prompt = document.getElementById("promptInput").value.trim();
            if(!prompt) {{
                alert("Por favor, digite um prompt operacional válido!");
                return;
            }}

            const runBtn = document.getElementById("runBtn");
            runBtn.disabled = true;
            runBtn.innerHTML = `<span>PROCESSANDO PAGINAÇÃO...</span>`;

            const consoleContainer = document.getElementById("consoleLog");
            consoleContainer.innerHTML += `<div class="text-neutral-500 font-mono border-t border-grok pt-2">---------------- INICIANDO EXECUÇÃO INTEGRAL ----------------</div>`;

            // Prepare API call
            try {{
                const response = await fetch("/api/run-orchestrator", {{
                    method: "POST",
                    headers: {{
                        "Content-Type": "application/json"
                    }},
                    body: JSON.stringify({{
                        prompt: prompt,
                        session_id: "session_" + Math.floor(Math.random()*10000),
                        image: fileBase64,
                        provider: document.getElementById("providerSelect").value
                    }})
                }});

                const data = await response.json();
                if(data.success && data.logs) {{
                    // Stream simulation updates sequentially in UI
                    let index = 0;
                    function printNext() {{
                        if (index < data.logs.length) {{
                            const log = data.logs[index];
                            updateNodeUI(log.step, log.status);
                            
                            let printText = `<div><span class="text-[#00DDFF]">[${{log.agent || 'System'}}]:</span> ${{log.status}}</div>`;
                            
                            if (log.step === "supervisor_plano" && log.plan) {{
                                printText += `<div class="pl-4 text-xs text-neutral-400 bg-neutral-900 border-l-2 border-[#00DDFF] p-2 rounded">
                                    <strong>Análise:</strong> ${{log.plan.analise_problema}}<br>
                                    <strong>Plano:</strong><br>
                                    ${{log.plan.plano_de_acao.map(p => "• " + p).join("<br>")}}
                                </div>`;
                            }}

                            if (log.step === "coder_completo") {{
                                printText += `<div class="pl-4 text-xs text-emerald-400 bg-neutral-900 border-l-2 border-emerald-500 p-2 rounded">
                                    <strong>Código Python Ativo:</strong>
                                    <pre class="overflow-x-auto text-[10px]">${{log.code}}</pre>
                                    <strong class="block mt-2">Saída de Terminal (Segura):</strong>
                                    <p class="text-neutral-300 bg-black p-1.5 font-mono text-[10px] border border-grok rounded mt-1">${{log.output}}</p>
                                </div>`;
                            }}

                            if (log.step === "critic_completo") {{
                                const color = log.decision === "APROVADO" ? "text-emerald-400" : "text-yellow-400";
                                printText += `<div class="pl-4 text-xs ${{color}} bg-neutral-900 border-l-2 border-neutral-700 p-2 rounded">
                                    <strong>Decisão de Auditoria:</strong> ${{log.decision}}<br>
                                    <strong>Opinião Técnica:</strong> ${{log.report}}
                                </div>`;
                            }}

                            consoleContainer.innerHTML += printText;
                            consoleContainer.scrollTop = consoleContainer.scrollHeight;
                            
                            index++;
                            setTimeout(printNext, 1200); // 1.2s delay to fully showcase agent coordination
                        }} else {{
                            runBtn.disabled = false;
                            runBtn.innerHTML = `<span>DISPARAR AGENTES</span> <i data-lucide="arrow-right" class="h-3.5 w-3.5"></i>`;
                            lucide.createIcons();
                        }}
                    }}
                    printNext();
                }} else {{
                    alert("Erro ao executar pipeline multiagentes.");
                    runBtn.disabled = false;
                    runBtn.innerHTML = `<span>DISPARAR AGENTES</span> <i data-lucide="arrow-right" class="h-3.5 w-3.5"></i>`;
                }}
            } catch(e) {{
                consoleContainer.innerHTML += `<div class="text-red-500">[NEXUS FAULT]: Falha na orquestração: ${{e.message}}</div>`;
                runBtn.disabled = false;
                runBtn.innerHTML = `<span>DISPARAR AGENTES</span>`;
            }}
            
            // Re-instanciate icons
            lucide.createIcons();
        }}

        // Initialize icons on mount
        lucide.createIcons();
    </script>
</body>
</html>
"""
    return HTMLResponse(content=html_content)


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
