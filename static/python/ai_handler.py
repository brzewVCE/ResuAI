# ai_handler.py (LangChain version)
import json
import os
import re
from pydantic import BaseModel, Field

# Global variables
CONFIG = None
MODEL = None

# Pydantic Schemas for Structured Output
class BulletsOutput(BaseModel):
    bullets: list[str] = Field(description="Lista punktów opisujących doświadczenie zawodowe")

class SkillCategory(BaseModel):
    category: str = Field(description="Nazwa kategorii umiejętności, np. Języki programowania")
    skills: list[str] = Field(description="Lista umiejętności w danej kategorii")

class SkillsOutput(BaseModel):
    skill_categories: list[SkillCategory] = Field(description="Kategorie umiejętności")

class ProjectDescriptionOutput(BaseModel):
    project_description: str = Field(description="Zwięzły, profesjonalny opis projektu")


def load_prompt_from_file(prompt_name, language="pl"):
    """Load prompt from txt file in static/prompts folder"""
    prompt_file = f"{prompt_name}_{language}.txt"
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'prompts', prompt_file)
    
    try:
        if not os.path.exists(prompt_path):
            print(f"DEBUG: Prompt file does not exist: {prompt_path}")
            return None
            
        with open(prompt_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                print(f"DEBUG: Prompt file is empty: {prompt_path}")
                return None
            return content
    except Exception as e:
        print(f"DEBUG: Error loading prompt {prompt_path}: {e}")
        return None

def load_config():
    """Load AI configuration from ai_config.json"""
    global CONFIG
    ai_config_path = os.path.join(os.path.dirname(__file__), '..', 'scripts', 'ai_config.json')
    
    try:
        if os.path.exists(ai_config_path):
            with open(ai_config_path, 'r', encoding='utf-8') as f:
                CONFIG = json.load(f)
                print("DEBUG: AI config loaded successfully")
            return True
        else:
            print(f"DEBUG: AI config file not found at {ai_config_path}")
            CONFIG = None
            return False
    except Exception as e:
        print(f"DEBUG: Error loading AI config: {e}")
        CONFIG = None
        return False

def get_api_key_from_sources():
    """Get API key from config or environment"""
    if CONFIG and 'api_key' in CONFIG:
        return CONFIG['api_key']
    return os.environ.get("GEMINI_API_KEY", "") or os.environ.get("OPENAI_API_KEY", "")

def initialize_llm():
    """Initialize LLM using LangChain supporting multiple providers"""
    global MODEL
    try:
        provider = CONFIG.get("provider", "google_genai") if CONFIG else "google_genai"
        model_name = CONFIG.get("model_name", "gemini-2.5-flash-lite") if CONFIG else "gemini-2.5-flash-lite"
        base_url = CONFIG.get("base_url", "").strip() if CONFIG else ""
        api_key = get_api_key_from_sources()

        if provider not in ["ollama", "local"] and (not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE"):
            print("DEBUG: No valid API key found for LLM initialization")
            MODEL = None
            return False

        print(f"DEBUG: Initializing LangChain LLM (provider={provider}, model={model_name}, base_url={base_url})...")
        
        if provider in ["google_genai", "google", "gemini"]:
            from langchain_google_genai import ChatGoogleGenerativeAI
            MODEL = ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=api_key,
                temperature=0.7
            )
        elif provider == "openai":
            from langchain_openai import ChatOpenAI
            kwargs = {"model": model_name, "api_key": api_key or "not-needed", "temperature": 0.7}
            if base_url:
                kwargs["base_url"] = base_url
            MODEL = ChatOpenAI(**kwargs)
        elif provider in ["ollama", "local"]:
            try:
                from langchain_ollama import ChatOllama
                MODEL = ChatOllama(
                    model=model_name,
                    base_url=base_url or "http://localhost:11434",
                    temperature=0.7
                )
            except Exception as e_ollama:
                print(f"DEBUG: Falling back to langchain_community ChatOllama: {e_ollama}")
                from langchain_community.chat_models import ChatOllama
                MODEL = ChatOllama(
                    model=model_name,
                    base_url=base_url or "http://localhost:11434",
                    temperature=0.7
                )
        else:
            from langchain.chat_models import init_chat_model
            kwargs = {"model": model_name, "model_provider": provider, "api_key": api_key}
            if base_url:
                kwargs["base_url"] = base_url
            MODEL = init_chat_model(**kwargs)
            
        print("DEBUG: LangChain LLM initialized successfully")
        return True
    except Exception as e:
        print(f"DEBUG: Error initializing LLM with LangChain: {e}")
        import traceback
        print(f"DEBUG: Full traceback: {traceback.format_exc()}")
        MODEL = None
        return False

def _extract_text(res_content):
    """Helper to extract string content from LangChain response"""
    if isinstance(res_content, str):
        return res_content
    if isinstance(res_content, list):
        parts = []
        for part in res_content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict) and "text" in part:
                parts.append(part["text"])
            elif hasattr(part, "text"):
                parts.append(part.text)
        return "".join(parts)
    return str(res_content)

def generate_job_title(user_description, job_context="", company="", language="pl"):
    """Generate a professional job title from user description"""
    if not MODEL:
        return {"error": "AI model not initialized"}
    
    try:
        prompt_template = load_prompt_from_file("job_title", language)
        if not prompt_template:
            return {"error": "Could not load prompt template" if language == "en" else "Nie można załadować szablonu promptu"}
        
        prompt = prompt_template.format(
            user_description=user_description,
            company=company,
            job_context=job_context
        )

        response = MODEL.invoke(prompt)
        text_output = _extract_text(response.content).strip()
        
        return {"generated_title": text_output}
        
    except Exception as e:
        print(f"DEBUG: Error generating job title: {e}")
        return {"error": f"Błąd generowania tytułu: {str(e)}" if language == "pl" else f"Error generating title: {str(e)}"}

def generate_bullet_points(user_description, job_context="", company="", num_bullets=3, language="pl"):
    """Generate bullet points from user's natural language description"""
    if not MODEL:
        return {"error": "AI model not initialized"}
    
    try:
        prompt_template = load_prompt_from_file("bullet_points", language)
        if not prompt_template:
            return {"error": "Could not load prompt template" if language == "en" else "Nie można załadować szablonu promptu"}
        
        prompt = prompt_template.format(
            num_bullets=num_bullets,
            user_description=user_description,
            company=company,
            job_context=job_context
        )

        try:
            structured_llm = MODEL.with_structured_output(BulletsOutput)
            result = structured_llm.invoke(prompt)
            if result and hasattr(result, "bullets"):
                return {"generated_bullets": result.bullets}
        except Exception as e_struct:
            print(f"DEBUG: Structured output fallback for bullets: {e_struct}")
            
        # Fallback to direct text invoke
        response = MODEL.invoke(prompt)
        text_output = _extract_text(response.content).strip()
        json_match = re.search(r'\{.*\}', text_output, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
            return {"generated_bullets": parsed.get("bullets", [])}
            
        return {"generated_bullets": [text_output]}
        
    except json.JSONDecodeError as e:
        print(f"DEBUG: JSON decode error: {e}")
        return {"error": "Błąd parsowania odpowiedzi AI" if language == "pl" else "Error parsing AI response"}
    except Exception as e:
        print(f"DEBUG: Error generating bullets: {e}")
        return {"error": f"Błąd generowania bullet pointów: {str(e)}" if language == "pl" else f"Error generating bullet points: {str(e)}"}

def generate_skills_from_description(user_description, job_context="", language="pl"):
    """Generate skills categories from user's description"""
    if not MODEL:
        return {"error": "AI model not initialized"}
    
    try:
        prompt_template = load_prompt_from_file("skills", language)
        if not prompt_template:
            return {"error": "Could not load prompt template" if language == "en" else "Nie można załadować szablonu promptu"}
        
        prompt = prompt_template.format(
            user_description=user_description,
            job_context=job_context
        )

        try:
            structured_llm = MODEL.with_structured_output(SkillsOutput)
            result = structured_llm.invoke(prompt)
            if result and hasattr(result, "skill_categories"):
                categories_list = [sc.model_dump() for sc in result.skill_categories]
                return {"generated_skills": categories_list}
        except Exception as e_struct:
            print(f"DEBUG: Structured output fallback for skills: {e_struct}")

        # Fallback
        response = MODEL.invoke(prompt)
        text_output = _extract_text(response.content).strip()
        json_match = re.search(r'\{.*\}', text_output, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
            return {"generated_skills": parsed.get("skill_categories", [])}

        return {"generated_skills": []}
        
    except json.JSONDecodeError as e:
        print(f"DEBUG: JSON decode error: {e}")
        return {"error": "Błąd parsowania odpowiedzi AI" if language == "pl" else "Error parsing AI response"}
    except Exception as e:
        print(f"DEBUG: Error generating skills: {e}")
        return {"error": f"Błąd generowania umiejętności: {str(e)}" if language == "pl" else f"Error generating skills: {str(e)}"}

def generate_project_description(user_description, job_context="", language="pl"):
    """Generate project description from user's natural language description"""
    if not MODEL:
        return {"error": "AI model not initialized"}
    
    try:
        prompt_template = load_prompt_from_file("project_description", language)
        if not prompt_template:
            return {"error": "Could not load prompt template" if language == "en" else "Nie można załadować szablonu promptu"}
        
        prompt = prompt_template.format(
            user_description=user_description,
            job_context=job_context
        )

        try:
            structured_llm = MODEL.with_structured_output(ProjectDescriptionOutput)
            result = structured_llm.invoke(prompt)
            if result and hasattr(result, "project_description"):
                return {"generated_description": result.project_description}
        except Exception as e_struct:
            print(f"DEBUG: Structured output fallback for project description: {e_struct}")

        response = MODEL.invoke(prompt)
        text_output = _extract_text(response.content).strip()
        return {"generated_description": text_output}
        
    except Exception as e:
        print(f"DEBUG: Error generating project description: {e}")
        return {"error": f"Błąd generowania opisu projektu: {str(e)}" if language == "pl" else f"Error generating project description: {str(e)}"}

def generate_cover_letter(resume_data, job_context="", language="pl"):
    """Generate cover letter from resume data and job context"""
    if not MODEL:
        return {"error": "AI model not initialized"}
    
    try:
        prompt_template = load_prompt_from_file("cover_letter", language)
        if not prompt_template:
            return {"error": "Could not load prompt template" if language == "en" else "Nie można załadować szablonu promptu"}
        
        # Format experience without personal details
        experience_list = []
        for exp in resume_data.get('experience', []):
            exp_text = f"{exp.get('title', '')} at {exp.get('company', '')} ({exp.get('date', '')})"
            if exp.get('bullets'):
                bullets_text = '; '.join(exp['bullets'])
                exp_text += f": {bullets_text}"
            experience_list.append(exp_text)
        experience_text = '; '.join(experience_list)
        
        # Format education
        education_list = []
        for edu in resume_data.get('education', []):
            edu_text = f"{edu.get('degree', '')} from {edu.get('university', '')} ({edu.get('date', '')})"
            education_list.append(edu_text)
        education_text = '; '.join(education_list)
        
        # Format skills
        skills_list = []
        for skill_cat in resume_data.get('skills', []):
            cat_name = skill_cat.get('category', '')
            skills_in_cat = ', '.join(skill_cat.get('skills', []))
            if cat_name and skills_in_cat:
                skills_list.append(f"{cat_name}: {skills_in_cat}")
        skills_text = '; '.join(skills_list)
        
        # Format projects
        projects_list = []
        for proj in resume_data.get('projects', []):
            proj_text = f"{proj.get('title', '')}: {proj.get('description', '')}"
            if proj.get('technologies'):
                proj_text += f" (Technologies: {proj['technologies']})"
            projects_list.append(proj_text)
        projects_text = '; '.join(projects_list)
        
        prompt = prompt_template.format(
            experience=experience_text,
            education=education_text,
            skills=skills_text,
            projects=projects_text,
            job_context=job_context
        )

        response = MODEL.invoke(prompt)
        cover_letter_content = _extract_text(response.content).strip()
        
        # Remove any markdown formatting if present
        if cover_letter_content.startswith('```') and cover_letter_content.endswith('```'):
            lines = cover_letter_content.split('\n')
            if len(lines) > 2:
                cover_letter_content = '\n'.join(lines[1:-1])
        
        print(f"DEBUG: Generated cover letter length: {len(cover_letter_content)} characters")
        return {"generated_cover_letter": cover_letter_content}
        
    except Exception as e:
        print(f"DEBUG: Error generating cover letter: {e}")
        return {"error": f"Błąd generowania listu motywacyjnego: {str(e)}" if language == "pl" else f"Error generating cover letter: {str(e)}"}

def check_api_key_validity():
    """Check if API key is valid and return status"""
    provider = CONFIG.get("provider", "google_genai") if CONFIG else "google_genai"
    if provider in ["ollama", "local"]:
        return 3, "Lokalny model (Ollama)", True
        
    api_key = get_api_key_from_sources()
    
    if not api_key:
        return 0, "Brak klucza API", False
    elif api_key == "YOUR_GEMINI_API_KEY_HERE":
        return 1, "Klucz API nie został ustawiony", False
    elif len(api_key) < 10:
        return 2, "Klucz API wydaje się nieprawidłowy", False
    else:
        return 3, "Klucz API jest ustawiony", True
