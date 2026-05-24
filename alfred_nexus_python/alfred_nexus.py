# -*- coding: utf-8 -*-
"""
Alfred Nexus - Core Orchestration Engine
Implements the multi-agent graph/pipeline state machine replicating LangGraph behavior.
Executes iterative self-repair reasoning for coder agents, tool callbacks, and RAG compilation.
"""

import os
import uuid
import json
import re
from typing import Dict, Any, List, Generator
from agents import SupervisorAgent, ResearcherAgent, CoderAgent, CriticAgent, MultimodalAgent
from memory import AlfredGlobalMemory
from tools import ALL_TOOLS

class AlfredNexusFramework:
    """
    Central multi-agent orchestrator integrating memory pipelines, tool execution
    and autonomous routing mimicking a LangGraph DAG execution flow.
    """
    def __init__(self, provider: str = "ollama", config: Dict[str, str] = None):
        self.provider = provider
        self.config = config or {
            "supervisor_model": "qwen2.5-coder:14b",
            "researcher_model": "qwen2.5:14b",
            "coder_model": "qwen2.5-coder:14b",
            "critic_model": "qwen2.5:14b",
            "multimodal_model": "llava:13b"
        }
        
        # Instantiate Agents with consistent provider settings
        self.supervisor = SupervisorAgent(self.provider, self.config["supervisor_model"])
        self.researcher = ResearcherAgent(self.provider, self.config["researcher_model"])
        self.coder = CoderAgent(self.provider, self.config["coder_model"])
        self.critic = CriticAgent(self.provider, self.config["critic_model"])
        self.multimodal = MultimodalAgent(self.provider, self.config["multimodal_model"])
        
        # Instantiate Memory
        self.memory = AlfredGlobalMemory()

    def run(self, prompt: str, session_id: str = None, img_b64: str = None) -> Generator[Dict[str, Any], None, None]:
        """
        Runs the full multi-agent pipeline and yields progress steps for interactive UIs.
        """
        if not session_id:
            session_id = str(uuid.uuid4())[:8]

        yield {
            "step": "inicio",
            "status": "Iniciando Alfred Nexus...",
            "session_id": session_id,
            "agent": "Nexus System"
        }

        # -------------------------------------------------------------
        # STEP 1: CONTEXT RECOVERY & MULTIMODAL INGESTION
        # -------------------------------------------------------------
        context = self.memory.remember_context(prompt, session_id)
        
        multimodal_insight = ""
        if img_b64:
            yield {
                "step": "multimodal",
                "status": "Ingerindo e analisando imagem carregada no pipeline...",
                "agent": "Multimodal Agent"
            }
            multimodal_insight = self.multimodal.call_llm("Analise este documento/imagem e me dê as informações chaves contidas.", img_b64)
            yield {
                "step": "multimodal_completo",
                "status": "Análise de imagem concluída com sucesso.",
                "insights": multimodal_insight,
                "agent": "Multimodal Agent"
            }
            
        # Incorporate context and multimodal insights into prompt for Supervisor
        enhanced_prompt = f"""Solicitação Atual do Usuário:
{prompt}

{f"Análise Multimodal de Imagem: {multimodal_insight}" if multimodal_insight else ""}

Histórico de Memória RAG Recuperado:
{context}"""

        # -------------------------------------------------------------
        # STEP 2: SUPERVISOR ANALYZING & ROUTING
        # -------------------------------------------------------------
        yield {
            "step": "supervisor",
            "status": "Analisando objetivos e traçando plano multi-agente...",
            "agent": "Supervisor Agent"
        }
        
        supervisor_raw = self.supervisor.call_llm(enhanced_prompt)
        
        # Attempt to parse json structure
        try:
            # Strip markdown json blocks if models put them
            cleaned_json = supervisor_raw
            if "```" in cleaned_json:
                cleaned_json = re.sub(r"```(json)?", "", cleaned_json, flags=re.IGNORECASE).strip()
            plan = json.loads(cleaned_json)
        except Exception:
            plan = {
                "analise_problema": "Análise textual fallback por problemas de formato JSON no modelo.",
                "plano_de_acao": ["Pesquisar contexto via web search.", "Escrever script de modelagem.", "Avaliar conformidades."],
                "delegar_pesquisa": f"Pesquise detalhes referentes a: {prompt}",
                "delegar_codigo": f"Gere o script resolvendo: {prompt}"
            }

        yield {
            "step": "supervisor_plano",
            "status": "Plano de ação delineado com sucesso.",
            "plan": plan,
            "agent": "Supervisor Agent"
        }

        # -------------------------------------------------------------
        # STEP 3: RESEARCH & INFORMATION COLLECTION
        # -------------------------------------------------------------
        research_objective = plan.get("delegar_pesquisa", prompt)
        yield {
            "step": "researcher",
            "status": f"Executando buscas e compilando inteligência... (Foco: '{research_objective[:60]}...')",
            "agent": "Researcher Agent"
        }
        
        # Execute search tool simulation (use terms extracted from query)
        search_terms = research_objective[:100]
        search_raw_results = ALL_TOOLS["web_search"](search_terms)
        
        search_summary_str = "\n".join([f"- Title: {r['title']}\n  Snippet: {r['snippet']}\n  Link: {r['link']}" for r in search_raw_results])
        
        researcher_instructions = f"""Objetivo da Pesquisa: {research_objective}
Resultados Brutos das ferramentas de busca:
{search_summary_str}"""

        research_report = self.researcher.call_llm(researcher_instructions)
        
        # Learn from research
        self.memory.learn_fact(session_id, f"Fatos de Pesquisa para {search_terms}: {research_report[:400]}")
        self.memory.sql_db.log_agent_step(session_id, "Researcher Agent", "Busca em DuckDuckGo concluída.", "web_search", research_report)

        yield {
            "step": "researcher_completo",
            "status": "Relatório de pesquisa consolidado.",
            "report": research_report,
            "search_results": search_raw_results,
            "agent": "Researcher Agent"
        }

        # -------------------------------------------------------------
        # STEP 4: CODER AGENT - CODE WRITING & INTERACTIVE REPAIR
        # -------------------------------------------------------------
        coder_objective = plan.get("delegar_codigo", prompt)
        yield {
            "step": "coder",
            "status": "Iniciando síntese de código e motor de execução local...",
            "agent": "Coder Agent"
        }
        
        coder_instructions = f"""Instrução do Script: {coder_objective}
Conhecimento adcional coletado pelo Pesquisador:
{research_report}"""

        # Execute code in loop with Self-Reflection
        code_draft = ""
        execution_output = ""
        is_success = False
        max_attempts = 3
        
        for attempt in range(1, max_attempts + 1):
            yield {
                "step": "coder_tentativa",
                "status": f"Gerando versão do script... (Tentativa {attempt}/{max_attempts})",
                "agent": "Coder Agent"
            }
            
            prompt_context = coder_instructions
            if attempt > 1:
                prompt_context += f"""\n\nSua tentativa anterior continha erros de compilação ou de lógica!
Código anterior:
{code_draft}

Erro de Execução apresentado:
{execution_output}

Por favor, analise a exceção, aplique self-reflection, altere o código e forneça uma versão corrigida robusta."""

            code_draft = self.coder.call_llm(prompt_context)
            
            # Extract script from blocks
            python_code = ""
            code_blocks = re.findall(r"```python(.*?)```", code_draft, re.DOTALL)
            if code_blocks:
                python_code = code_blocks[0].strip()
            else:
                # Secondary matching
                secondary = re.findall(r"```(.*?)```", code_draft, re.DOTALL)
                python_code = secondary[0].strip() if secondary else code_draft
                
            yield {
                "step": "coder_executando",
                "status": f"Testando execução segura do script... (Tentativa {attempt}/{max_attempts})",
                "code": python_code,
                "agent": "Coder Agent"
            }
            
            # Run code tool
            run_result = ALL_TOOLS["code_execution"](python_code, timeout=12)
            execution_output = run_result["output"]
            is_success = run_result["success"]
            
            self.memory.sql_db.log_agent_step(
                session_id, 
                "Coder Agent", 
                f"Executando script na tentativa {attempt}.", 
                "code_execution", 
                f"Status: {is_success}\nOutput:\n{execution_output}"
            )
            
            if is_success:
                break
                
        yield {
            "step": "coder_completo",
            "status": "Etapa do compilador de software finalizada.",
            "code": python_code,
            "success": is_success,
            "output": execution_output,
            "agent": "Coder Agent"
        }

        # -------------------------------------------------------------
        # STEP 5: CRITIC AGENT / AUDITING & VERIFICATION
        # -------------------------------------------------------------
        yield {
            "step": "critic",
            "status": "Auditando integridade do pipeline e resultados...",
            "agent": "Critic/Verifier Agent"
        }
        
        critic_instruction = f"""Instruções do Usuário: {prompt}
Código Final Gerado:
{python_code}

Retorno do console no teste de execução:
{execution_output}"""

        critic_report = self.critic.call_llm(critic_instruction)
        self.memory.sql_db.log_agent_step(session_id, "Critic Agent", "Auditoria de integridade finalizada.", "autoverificacao", critic_report)
        
        decision = "APROVADO" if "aprovado" in critic_report.lower() else "REVISÃO RECOMENDADA"
        
        yield {
            "step": "critic_completo",
            "status": f"Auditoria concluída com decisão: {decision}",
            "report": critic_report,
            "decision": decision,
            "agent": "Critic/Verifier Agent"
        }

        # -------------------------------------------------------------
        # STEP 6: CONVERT KNOWLEDGE & PERSIST SESSION SUMMARY
        # -------------------------------------------------------------
        yield {
            "step": "memory",
            "status": "Sincronizando novas descobertas na memória persistente...",
            "agent": "Memory Agent"
        }
        
        # Formulate final summarized checkpoint of state to store in SQLite
        summary_prompt = f"""Crie um sumário factual mestre de uma linha resumindo a realização desta tarefa:
Pergunta: {prompt}
Resultado técnico: {decision} / O código compilou perfeitamente? {'Sim' if is_success else 'Não'}
Pesquisa principal: {research_report[:120]}"""

        short_fact_summary = self.supervisor.call_llm(summary_prompt)
        self.memory.sql_db.save_summary(session_id, f"Resumo da Tarefa: {short_fact_summary}")
        
        # Add to vector memory
        self.memory.learn_fact(session_id, f"Tarefa Concluída: {prompt}. Código gerado: {python_code[:200]}")

        yield {
            "step": "finalizado",
            "status": "Alfred Nexus encerrou a orquestração com sucesso!",
            "session_id": session_id,
            "summary": short_fact_summary,
            "agent": "Nexus System"
        }


# ========================================================
# CONSOLE DRY RUN VERIFICATION
# ========================================================
if __name__ == "__main__":
    print("Iniciando Verificação Offline do Alfred Nexus...")
    nexus = AlfredNexusFramework(provider="ollama")
    for update in nexus.run("Crie um script em Python para extrair as principais notícias de IA do dia"):
        print(f"[{update.get('agent', 'Nexus')}] {update.get('status')}")
        if update.get("step") == "finalizado":
            print(f"Orquestração Finalizada! ID Sessão: {update.get('session_id')}")
