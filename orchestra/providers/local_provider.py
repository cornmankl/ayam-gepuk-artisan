"""
Local Model Provider - Run models locally without API keys
"""

import asyncio
import logging
import os
from typing import Dict, Any
from .base_provider import BaseProvider

class LocalProvider(BaseProvider):
    """Local model provider using transformers library"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.model_name = config.get('model_name', 'llama-3.2-1b')
        self.model_path = config.get('model_path', f'./models/{self.model_name}')
        self.device = config.get('device', 'cpu')
        self.model = None
        self.tokenizer = None
        
    async def initialize(self):
        """Initialize the local model"""
        try:
            # Import transformers
            from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
            import torch
            
            # Check if model exists locally
            if not os.path.exists(self.model_path):
                self.logger.info(f"Downloading model {self.model_name}...")
                await self._download_model()
            
            # Load model and tokenizer
            self.logger.info(f"Loading local model from {self.model_path}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                torch_dtype=torch.float16 if self.device == 'cuda' else torch.float32,
                device_map=self.device if self.device == 'cuda' else None
            )
            
            if self.device == 'cpu':
                self.model = self.model.to('cpu')
            
            # Create pipeline
            self.pipeline = pipeline(
                'text-generation',
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == 'cuda' else -1
            )
            
            self.logger.info(f"Local model {self.model_name} loaded successfully")
            
        except ImportError:
            self.logger.error("transformers library not installed. Run: pip install transformers torch")
            raise
        except Exception as e:
            self.logger.error(f"Failed to initialize local model: {e}")
            raise
    
    async def _download_model(self):
        """Download model from HuggingFace Hub"""
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM
            
            # Create models directory
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            
            # Map common model names to HuggingFace model IDs
            model_map = {
                'llama-3.2-1b': 'meta-llama/Llama-3.2-1B-Instruct',
                'qwen-1.8b': 'Qwen/Qwen2.5-1.5B-Instruct',
                'phi-3-mini': 'microsoft/Phi-3-mini-4k-instruct',
                'gemma-2b': 'google/gemma-2b-it'
            }
            
            hf_model_id = model_map.get(self.model_name, self.model_name)
            
            # Download tokenizer
            tokenizer = AutoTokenizer.from_pretrained(hf_model_id)
            tokenizer.save_pretrained(self.model_path)
            
            # Download model
            model = AutoModelForCausalLM.from_pretrained(hf_model_id)
            model.save_pretrained(self.model_path)
            
            self.logger.info(f"Model {hf_model_id} downloaded to {self.model_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to download model: {e}")
            raise
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using local model"""
        if not self.model or not self.tokenizer:
            await self.initialize()
        
        try:
            max_tokens = kwargs.get('max_tokens', 512)
            temperature = kwargs.get('temperature', 0.7)
            
            # Generate response using pipeline
            response = self.pipeline(
                prompt,
                max_new_tokens=max_tokens,
                temperature=temperature,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                return_full_text=False
            )
            
            if response and len(response) > 0:
                return response[0]['generated_text'].strip()
            else:
                return "No response generated"
                
        except Exception as e:
            self.logger.error(f"Local model generation error: {e}")
            return f"Error: Unable to generate response - {str(e)}"
    
    async def is_available(self) -> bool:
        """Check if the provider is available"""
        try:
            import transformers
            import torch
            return self.model is not None and self.tokenizer is not None
        except ImportError:
            return False
    
    async def health_check(self) -> bool:
        """Perform health check"""
        try:
            if not await self.is_available():
                return False
                
            test_response = await self.generate("Hello", max_tokens=10)
            return len(test_response) > 0 and not test_response.startswith("Error:")
        except:
            return False
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.model:
            del self.model
            self.model = None
        if self.tokenizer:
            del self.tokenizer
            self.tokenizer = None
        
        # Clear GPU memory if using CUDA
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except:
            pass