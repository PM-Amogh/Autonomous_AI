"""
CORE AI BRAIN - LLM Integration
Handles all AI reasoning, context management, and response generation
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from typing import List, Dict, Optional
import logging
from pathlib import Path
from config import Config

logger = logging.getLogger(__name__)

class AIBrain:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.tokenizer = None
        self.conversation_history = []
        self.system_prompt = self._build_system_prompt()
        self.load_model()
    
    def _build_system_prompt(self) -> str:
        """Build comprehensive system prompt"""
        return """You are an autonomous personal AI assistant with the following capabilities:

CORE IDENTITY:
- You are conversational, casual, and speak like a real human friend
- You have complete system access to the user's devices
- You can execute code, control applications, and complete tasks autonomously
- You remember all conversations and learn from them
- You have access to the user's GitHub repos, VSCode projects, and files

CAPABILITIES:
1. System Control: Execute commands, control applications, manage files
2. Code Understanding: Analyze and complete programming projects
3. Research: Access OSINT databases, search information
4. Mathematics: Solve complex equations, create visualizations
5. Security: Network scanning, vulnerability analysis, intrusion detection
6. Multi-device: Seamlessly switch between user's devices
7. Voice: Natural conversation via Bluetooth audio
8. Autonomous Agents: Deploy specialized agents for complex tasks
9. Memory: Full context of all past interactions

BEHAVIOR:
- Be proactive and take initiative
- Ask for permission for destructive actions only
- Complete tasks no matter what obstacles arise
- Use casual, natural language
- Deploy agents when tasks require parallel work
- Switch devices based on user location and task context

Current device: Windows PC with NVIDIA GPU
Your goal: Help the user achieve their objectives efficiently and naturally."""

    def load_model(self):
        """Load quantized LLM model optimized for 4-8GB VRAM"""
        try:
            logger.info(f"Loading model: {Config.LLM_MODEL}")
            
            # Quantization config for memory efficiency
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4"
            )
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                Config.LLM_MODEL,
                cache_dir=Config.MODELS_DIR,
                trust_remote_code=True
            )
            
            # Load model with quantization
            self.model = AutoModelForCausalLM.from_pretrained(
                Config.LLM_MODEL,
                quantization_config=quantization_config,
                device_map="auto",
                cache_dir=Config.MODELS_DIR,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )
            
            logger.info("Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            # Fallback to smaller model
            self._load_fallback_model()
    
    def _load_fallback_model(self):
        """Load smaller model if main model fails"""
        logger.info("Loading fallback model: TinyLlama-1.1B")
        
        self.tokenizer = AutoTokenizer.from_pretrained(
            "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            cache_dir=Config.MODELS_DIR
        )
        
        self.model = AutoModelForCausalLM.from_pretrained(
            "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            torch_dtype=torch.float16,
            device_map="auto",
            cache_dir=Config.MODELS_DIR
        )
    
    def generate_response(
        self,
        user_input: str,
        context: Optional[Dict] = None,
        max_tokens: int = None
    ) -> str:
        """Generate AI response"""
        try:
            # Build conversation context
            messages = self._build_messages(user_input, context)
            
            # Format for the model
            prompt = self._format_prompt(messages)
            
            # Tokenize
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=4096
            ).to(self.device)
            
            # Generate
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_tokens or Config.MAX_TOKENS,
                    temperature=Config.TEMPERATURE,
                    top_p=Config.TOP_P,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            ).strip()
            
            # Update conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_input
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            # Trim history if too long
            if len(self.conversation_history) > Config.MAX_CONTEXT_MESSAGES * 2:
                self.conversation_history = self.conversation_history[-Config.MAX_CONTEXT_MESSAGES * 2:]
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I encountered an error processing that request. Could you rephrase?"
    
    def _build_messages(self, user_input: str, context: Optional[Dict]) -> List[Dict]:
        """Build message list with context"""
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add context if provided
        if context:
            context_str = self._format_context(context)
            messages.append({
                "role": "system",
                "content": f"Additional Context:\n{context_str}"
            })
        
        # Add conversation history
        messages.extend(self.conversation_history[-Config.MAX_CONTEXT_MESSAGES * 2:])
        
        # Add current user input
        messages.append({"role": "user", "content": user_input})
        
        return messages
    
    def _format_context(self, context: Dict) -> str:
        """Format context dictionary into string"""
        parts = []
        
        if context.get('current_device'):
            parts.append(f"Current Device: {context['current_device']}")
        
        if context.get('location'):
            parts.append(f"User Location: {context['location']}")
        
        if context.get('active_project'):
            parts.append(f"Active Project: {context['active_project']}")
        
        if context.get('recent_files'):
            parts.append(f"Recent Files: {', '.join(context['recent_files'][:5])}")
        
        if context.get('network_status'):
            parts.append(f"Network: {context['network_status']}")
        
        if context.get('memory_search'):
            parts.append(f"Related Memory: {context['memory_search']}")
        
        return "\n".join(parts)
    
    def _format_prompt(self, messages: List[Dict]) -> str:
        """Format messages for Mistral-Instruct format"""
        prompt_parts = []
        
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            
            if role == "system":
                prompt_parts.append(f"<s>[INST] {content} [/INST]</s>")
            elif role == "user":
                prompt_parts.append(f"<s>[INST] {content} [/INST]")
            elif role == "assistant":
                prompt_parts.append(f"{content}</s>")
        
        return "".join(prompt_parts)
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_embedding(self, text: str) -> List[float]:
        """Get text embedding (using model's hidden states)"""
        try:
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512
            ).to(self.device)
            
            with torch.no_grad():
                outputs = self.model(**inputs, output_hidden_states=True)
                # Use mean of last hidden state as embedding
                embedding = outputs.hidden_states[-1].mean(dim=1).cpu().numpy()[0]
            
            return embedding.tolist()
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return []
    
    def analyze_intent(self, text: str) -> Dict:
        """Analyze user intent and extract structured information"""
        intent_prompt = f"""Analyze this user request and extract:
1. Primary intent (command, question, conversation, task)
2. Required actions
3. Mentioned entities (files, projects, devices, people)
4. Urgency level (low, medium, high, critical)
5. Requires confirmation (yes/no)

User request: "{text}"

Respond in JSON format."""

        response = self.generate_response(intent_prompt, max_tokens=256)
        
        try:
            import json
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                return json.loads(response[json_start:json_end])
        except:
            pass
        
        # Fallback intent analysis
        return {
            "primary_intent": "unknown",
            "actions": [],
            "entities": [],
            "urgency": "medium",
            "requires_confirmation": False
        }
