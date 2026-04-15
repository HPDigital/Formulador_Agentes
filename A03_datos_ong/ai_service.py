"""Servicio de IA standalone — cliente LLM independiente.

Soporta Anthropic (Claude) y OpenAI (GPT). Cada agente incluye
su propia copia de este modulo para ser 100% autonomo.
"""
import json
import os
import time
import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class LLMResult:
    """Resultado de una llamada al LLM."""
    success: bool
    content: str = ''
    error: str = ''
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: int = 0
    provider: str = ''
    model: str = ''


class AIService:
    """Cliente LLM unificado para Anthropic y OpenAI."""

    def __init__(self, provider: str = 'anthropic', api_key: Optional[str] = None,
                 model: Optional[str] = None):
        self.provider = provider
        if provider == 'anthropic':
            self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY', '')
            self.model = model or os.getenv('ANTHROPIC_MODEL', 'claude-sonnet-4-20250514')
            self.base_url = 'https://api.anthropic.com/v1/messages'
        elif provider == 'openai':
            self.api_key = api_key or os.getenv('OPENAI_API_KEY', '')
            self.model = model or os.getenv('OPENAI_MODEL', 'gpt-5.4')
            self.base_url = 'https://api.openai.com/v1/chat/completions'
        else:
            raise ValueError(f'Provider no soportado: {provider}')

    def generate(self, messages: list[dict], max_tokens: int = 4000,
                 temperature: float = 0.3) -> LLMResult:
        """Genera una respuesta del LLM.

        Args:
            messages: Lista de mensajes [{role, content}]
            max_tokens: Tokens maximos de respuesta
            temperature: Temperatura de generacion

        Returns:
            LLMResult con el contenido o error
        """
        if not self.api_key:
            return LLMResult(
                success=False,
                error=f'API key no configurada para {self.provider}. '
                      f'Configure ANTHROPIC_API_KEY o OPENAI_API_KEY en .env'
            )

        start = time.time()
        try:
            if self.provider == 'anthropic':
                result = self._call_anthropic(messages, max_tokens, temperature)
            else:
                result = self._call_openai(messages, max_tokens, temperature)
            result.latency_ms = int((time.time() - start) * 1000)
            return result
        except Exception as e:
            return LLMResult(
                success=False,
                error=str(e),
                latency_ms=int((time.time() - start) * 1000),
                provider=self.provider,
                model=self.model,
            )

    def _call_anthropic(self, messages: list[dict], max_tokens: int,
                        temperature: float) -> LLMResult:
        """Llamada directa a la API de Anthropic via requests."""
        import requests

        # Separar system message
        system_content = ''
        chat_messages = []
        for msg in messages:
            if msg['role'] == 'system':
                system_content = msg['content']
            else:
                chat_messages.append(msg)

        payload = {
            'model': self.model,
            'max_tokens': max_tokens,
            'temperature': temperature,
            'messages': chat_messages,
        }
        if system_content:
            payload['system'] = system_content

        headers = {
            'x-api-key': self.api_key,
            'anthropic-version': '2023-06-01',
            'content-type': 'application/json',
        }

        resp = requests.post(self.base_url, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        data = resp.json()

        content = ''
        for block in data.get('content', []):
            if block.get('type') == 'text':
                content += block['text']

        usage = data.get('usage', {})
        return LLMResult(
            success=True,
            content=content,
            tokens_in=usage.get('input_tokens', 0),
            tokens_out=usage.get('output_tokens', 0),
            provider='anthropic',
            model=self.model,
        )

    def _call_openai(self, messages: list[dict], max_tokens: int,
                     temperature: float) -> LLMResult:
        """Llamada directa a la API de OpenAI via requests."""
        import requests

        payload = {
            'model': self.model,
            'max_tokens': max_tokens,
            'temperature': temperature,
            'messages': messages,
        }

        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
        }

        resp = requests.post(self.base_url, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        data = resp.json()

        content = data['choices'][0]['message']['content']
        usage = data.get('usage', {})
        return LLMResult(
            success=True,
            content=content,
            tokens_in=usage.get('prompt_tokens', 0),
            tokens_out=usage.get('completion_tokens', 0),
            provider='openai',
            model=self.model,
        )


# Instancia global (configurable via variables de entorno)
def get_ai_service(provider: Optional[str] = None) -> AIService:
    """Obtiene una instancia del servicio de IA."""
    prov = provider or os.getenv('LLM_PROVIDER', 'anthropic')
    return AIService(provider=prov)
