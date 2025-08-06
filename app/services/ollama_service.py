"""
Ollama Service for AI-powered analysis using DeepSeek model
"""

import logging
import json
import asyncio
from typing import Dict, Any, List, Optional
import requests
import aiohttp

from app.config import settings

class OllamaService:
    """Service for interacting with Ollama DeepSeek model"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.session = None
        self.available = False
    
    async def initialize(self):
        """Initialize Ollama service and check model availability"""
        try:
            # Check if Ollama is running
            self.session = aiohttp.ClientSession()
            await self._check_ollama_status()
            
            # Ensure DeepSeek model is available
            await self._ensure_model_available()
            
            self.available = True
            self.logger.info(f"✅ Ollama service initialized with model: {self.model}")
            
        except Exception as e:
            self.logger.warning(f"⚠️ Ollama service initialization failed: {e}")
            self.available = False
    
    async def _check_ollama_status(self):
        """Check if Ollama is running"""
        try:
            async with self.session.get(f"{self.base_url}/api/tags") as response:
                if response.status == 200:
                    self.logger.info("✅ Ollama service is running")
                else:
                    raise Exception(f"Ollama returned status: {response.status}")
        except Exception as e:
            self.logger.error(f"❌ Ollama not accessible: {e}")
            raise e
    
    async def _ensure_model_available(self):
        """Ensure DeepSeek model is available"""
        try:
            # List available models
            async with self.session.get(f"{self.base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    models = [model["name"] for model in data.get("models", [])]
                    
                    if self.model not in models:
                        self.logger.info(f"📥 Pulling DeepSeek model: {self.model}")
                        await self._pull_model()
                    else:
                        self.logger.info(f"✅ Model {self.model} is available")
                else:
                    raise Exception(f"Failed to list models: {response.status}")
        except Exception as e:
            self.logger.error(f"❌ Model availability check failed: {e}")
            raise e
    
    async def _pull_model(self):
        """Pull DeepSeek model if not available"""
        try:
            pull_data = {"name": self.model}
            async with self.session.post(
                f"{self.base_url}/api/pull",
                json=pull_data
            ) as response:
                if response.status == 200:
                    self.logger.info(f"✅ Successfully pulled model: {self.model}")
                else:
                    raise Exception(f"Failed to pull model: {response.status}")
        except Exception as e:
            self.logger.error(f"❌ Model pull failed: {e}")
            raise e
    
    async def analyze_scan_results(self, scan_results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze network scan results using AI"""
        if not self.available:
            self.logger.warning("Ollama not available, returning basic analysis")
            return {"ai_analysis": "AI analysis not available"}
        
        try:
            prompt = f"""
            Analyze the following network scan results and provide security insights:
            
            Target: {scan_results.get('target', 'Unknown')}
            Open Ports: {len(scan_results.get('open_ports', []))}
            Services: {scan_results.get('services', {})}
            
            Scan Results:
            {json.dumps(scan_results, indent=2)}
            
            Please provide:
            1. Security risk assessment
            2. Potential attack vectors
            3. Service configuration concerns
            4. Recommendations for further investigation
            
            Respond in JSON format with the following structure:
            {{
                "risk_assessment": "...",
                "attack_vectors": ["..."],
                "concerns": ["..."],
                "recommendations": ["..."]
            }}
            """
            
            analysis = await self._generate_response(prompt)
            return {"ai_analysis": analysis}
            
        except Exception as e:
            self.logger.error(f"❌ Scan analysis failed: {e}")
            return {"ai_analysis": f"Analysis failed: {str(e)}"}
    
    async def analyze_vulnerabilities(self, vulnerability_results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze vulnerability results using AI"""
        if not self.available:
            self.logger.warning("Ollama not available, returning basic analysis")
            return {"ai_vulnerability_analysis": "AI analysis not available"}
        
        try:
            vulnerabilities = vulnerability_results.get("vulnerabilities", [])
            
            prompt = f"""
            Analyze the following vulnerability assessment results:
            
            Target: {vulnerability_results.get('target', 'Unknown')}
            Total Vulnerabilities: {len(vulnerabilities)}
            
            Vulnerabilities:
            {json.dumps(vulnerabilities, indent=2)}
            
            Please provide:
            1. Risk prioritization based on exploitability and impact
            2. Potential exploit chains
            3. Business impact assessment
            4. Remediation strategy recommendations
            
            Respond in JSON format with the following structure:
            {{
                "risk_priority": "...",
                "exploit_chains": ["..."],
                "business_impact": "...",
                "remediation_strategy": ["..."]
            }}
            """
            
            analysis = await self._generate_response(prompt)
            return {"ai_vulnerability_analysis": analysis}
            
        except Exception as e:
            self.logger.error(f"❌ Vulnerability analysis failed: {e}")
            return {"ai_vulnerability_analysis": f"Analysis failed: {str(e)}"}
    
    async def generate_executive_summary(self, report_data: Dict[str, Any]) -> str:
        """Generate executive summary using AI"""
        if not self.available:
            return "AI-generated executive summary not available"
        
        try:
            prompt = f"""
            Generate an executive summary for the following penetration testing report:
            
            Target: {report_data.get('target', 'Unknown')}
            Total Vulnerabilities: {report_data.get('summary', {}).get('total_vulnerabilities', 0)}
            Risk Score: {report_data.get('summary', {}).get('risk_score', 0)}
            
            Key Findings:
            - Critical: {report_data.get('summary', {}).get('critical_count', 0)}
            - High: {report_data.get('summary', {}).get('high_count', 0)}
            - Medium: {report_data.get('summary', {}).get('medium_count', 0)}
            
            Create an executive summary that:
            1. Explains the security posture in business terms
            2. Highlights immediate risks and business impact
            3. Provides clear action items for leadership
            4. Includes timeline recommendations
            
            Keep it concise but comprehensive, suitable for C-level executives.
            """
            
            summary = await self._generate_response(prompt)
            return summary
            
        except Exception as e:
            self.logger.error(f"❌ Executive summary generation failed: {e}")
            return f"Executive summary generation failed: {str(e)}"
    
    async def _generate_response(self, prompt: str) -> str:
        """Generate response using Ollama API"""
        try:
            request_data = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "max_tokens": 2000
                }
            }
            
            async with self.session.post(
                f"{self.base_url}/api/generate",
                json=request_data,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("response", "No response generated")
                else:
                    raise Exception(f"Ollama API error: {response.status}")
                    
        except Exception as e:
            self.logger.error(f"❌ Response generation failed: {e}")
            raise e
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()
            self.logger.info("✅ Ollama service cleanup completed")

# Global Ollama service instance
ollama_service = OllamaService()
