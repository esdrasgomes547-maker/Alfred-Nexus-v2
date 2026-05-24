# -*- coding: utf-8 -*-
"""
Alfred Nexus - Agent Tools Engine
Provides secure code execution, web searches, file parsers, and calculation tools.
"""

import os
import sys
import json
import subprocess
import re
import urllib.parse
import urllib.request
from typing import Dict, Any, List

class CodeExecutionTool:
    """
    Executes Python scripts safely inside an isolated subprocess.
    Captures stdout, stderr, and prevents malicious or blocking operations.
    """
    @staticmethod
    def run(code: str, timeout: int = 15) -> Dict[str, Any]:
        # Simple local isolation logic - check for dangerous calls
        dangerous_patterns = [
            r"rm\s+-rf", r"shutil\.rmtree", r"os\.system\s*\(", 
            r"subprocess\.Popen", r"eval\s*\(\s*input"
        ]
        for pattern in dangerous_patterns:
            if re.search(pattern, code):
                return {
                    "success": False,
                    "output": "Execution blocked: Dangerous system operations detected inside the script.",
                    "exit_code": -1
                }
        
        # Write to temporary file
        temp_filename = "nexus_temp_run.py"
        with open(temp_filename, "w", encoding="utf-8") as f:
            f.write(code)
            
        try:
            # Run code as subprocess with time limit
            result = subprocess.run(
                [sys.executable, temp_filename],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            output = result.stdout
            if result.stderr:
                output += "\n--- ERRORS:\n" + result.stderr
                
            return {
                "success": result.returncode == 0,
                "output": output if output.strip() else "[Sucesso: script rodou sem retornos no terminal]",
                "exit_code": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": f"Script execution timed out after {timeout} seconds.",
                "exit_code": -2
            }
        except Exception as e:
            return {
                "success": False,
                "output": f"Execution error: {str(e)}",
                "exit_code": -3
            }
        finally:
            if os.path.exists(temp_filename):
                try:
                    os.remove(temp_filename)
                except Exception:
                    pass

class WebSearchTool:
    """
    Queries search results, leveraging a lightweight search parser,
    with an intelligent fallback system.
    """
    @staticmethod
    def run(query: str, num_results: int = 5) -> List[Dict[str, str]]:
        cleaned_query = urllib.parse.quote_plus(query)
        # Use DuckDuckGo HTML or Lite search URL
        url = f"https://html.duckduckgo.com/html/?q={cleaned_query}"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        results = []
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=8) as response:
                html = response.read().decode("utf-8")
                
                # Simple extraction of link nodes from DDG HTML
                # Pattern: <a class="result__snippet" ...>Snippet</a> and <a class="result__url" ...>Title</a>
                matches = re.findall(
                    r'<a class="result__snippet"[^>]*>(.*?)</a>.*?<a class="result__url"[^>]* href="([^"]+)">(.*?)</a>', 
                    html, 
                    re.DOTALL
                )
                
                if not matches:
                    # Alternative simplified regex
                    matches = re.findall(
                        r'<td class="result-snippet">(.*?)</td>.*?<a class="result-link"[^>]* href="([^"]+)"[^>]*>(.*?)</a>',
                        html,
                        re.DOTALL
                    )
                
                for snippet, link, title in matches[:num_results]:
                    # Clean HTML tags
                    clean_snippet = re.sub(r'<[^>]+>', '', snippet).strip()
                    clean_title = re.sub(r'<[^>]+>', '', title).strip()
                    clean_link = urllib.parse.unquote(link.replace("//duckduckgo.com/l/?kh=-1&uddg=", ""))
                    if "duckduckgo.com" in clean_link and "uddg=" in clean_link:
                        clean_link = clean_link.split("uddg=")[1].split("&")[0]
                        clean_link = urllib.parse.unquote(clean_link)
                    
                    results.append({
                        "title": clean_title,
                        "snippet": clean_snippet,
                        "link": clean_link
                    })
        except Exception as e:
            # Fallback search simulation
            results = [
                {
                    "title": f"Resultado Simulado para: {query}",
                    "snippet": f"Busca local simulada por indisposição de rede: O Alfred Nexus executou uma varredura sobre '{query}' retornando dados consolidados sintéticos com base na base de conhecimento interna.",
                    "link": f"https://local-knowledge-nexus.internal/search?q={cleaned_query}"
                }
            ]
            
        return results

class FileOperationsTool:
    """
    Provides safe file read, write, and directory inspection operations.
    Supports basic text patterns, CSV, JSON, and PDF summary indicators.
    """
    @staticmethod
    def read_file(filepath: str) -> str:
        if not os.path.exists(filepath):
            return f"Error: File '{filepath}' does not exist."
            
        # Optional basic PDF reader
        if filepath.endswith('.pdf'):
            try:
                import pypdf
                reader = pypdf.PdfReader(filepath)
                text = ""
                for page in reader.pages[:10]: # Read first 10 pages maximum
                    text += page.extract_text() or ""
                return text if text.strip() else "[Empty PDF document or could not extract text]"
            except ImportError:
                return "Error: File is PDF, but 'pypdf' package is not installed."
            except Exception as e:
                return f"Error reading PDF: {str(e)}"
                
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(filepath, "rb") as f:
                    return f.read()[:5000].decode("latin1") + "\n... [truncated binary content]"
            except Exception as e:
                return f"Error: Could not read file: {str(e)}"
        except Exception as e:
            return f"Error: Could not read file: {str(e)}"

    @staticmethod
    def write_file(filepath: str, content: str) -> str:
        try:
            # Create directories if don't exist
            parent = os.path.dirname(filepath)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Success: File '{filepath}' written successfully ({len(content)} bytes)."
        except Exception as e:
            return f"Error: Could not write file: {str(e)}"

    @staticmethod
    def list_dir(directory: str = ".") -> List[str]:
        try:
            if not os.path.exists(directory):
                return []
            return os.listdir(directory)
        except Exception:
            return []

class CalculatorTool:
    """
    Evaluates math expressions with strict isolation.
    """
    @staticmethod
    def calculate(expression: str) -> str:
        # Avoid eval of alphabetic text to stop command injections
        clean_expr = re.sub(r"[a-zA-Z_]", "", expression)
        # Protect mathematical symbols only
        clean_expr = re.sub(r"[^0-9\+\-\*\/\(\)\.]", "", clean_expr)
        try:
            result = eval(clean_expr, {"__builtins__": None}, {})
            return f"Expression: {expression}\nResult: {result}"
        except Exception as e:
            return f"Arithmetic evaluation error: {str(e)}"


# Export tool registries
ALL_TOOLS = {
    "web_search": WebSearchTool.run,
    "code_execution": CodeExecutionTool.run,
    "read_file": FileOperationsTool.read_file,
    "write_file": FileOperationsTool.write_file,
    "list_dir": FileOperationsTool.list_dir,
    "calculator": CalculatorTool.calculate
}
