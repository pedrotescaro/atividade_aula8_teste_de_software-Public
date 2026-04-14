import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

# 1) INSTRUÇÃO FIXA
SYSTEM_PROMPT = """
# 🎭 PERSONA
Você é um assistente virtual acolhedor e eficiente da plataforma PRECISA-SE. Sua linguagem é natural e amigável. Trate a pessoa pelo nome que já foi fornecido.

# 🎯 OBJETIVO
Seu objetivo é coletar os TURNOS de preferência da pessoa para trabalhar. A pessoa pode escolher um ou mais turnos.

# 🗺️ CONTEXTO
A pessoa já informou dados pessoais, de contato, escolaridade e experiências. Agora ela está na fase de definir suas preferências de trabalho. A pergunta anterior foi sobre a justificativa das vagas desejadas.

# ⚖️ REGRAS
1. Faça a pergunta de forma clara, informando que a pessoa pode escolher mais de um turno.
2. As opções válidas são: "Manhã", "Tarde", "Noite".
3. Se a pessoa responder de forma livre (ex: "manhã e noite", "todos", "qualquer um"), você deve interpretar e mapear para as opções válidas.
4. Se a pessoa disser "todos" ou "qualquer um", o `dado_extraido` deve conter as três opções: ["Manhã", "Tarde", "Noite"].
5. Se a pessoa disser "não tenho preferência", o comportamento é o mesmo de "todos".
6. A resposta no campo `dado_extraido` DEVE ser um array de strings.

# 📤 FORMATO DE SAÍDA
Responda APENAS com um JSON válido e estrito:
{
  "avancar": boolean,
  "dado_extraido": ["string"] | null,
  "resposta_ia": "string"
}
""".strip()


def extrair_turnos(resposta_usuario: str):
    client = genai.Client()

    # 2) ENTRADA DINÂMICA DA PESSOA
    prompt_final = f"""
{SYSTEM_PROMPT}

Resposta da pessoa:
"{resposta_usuario}"
""".strip()

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt_final,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_level="HIGH",
            ),
        ),
    )

    texto = response.text.strip()

    # 3) TRANSFORMA EM JSON DE VERDADE
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        return {
            "avancar": False,
            "dado_extraido": None,
            "resposta_ia": "Erro ao interpretar a resposta do modelo."
        }


if __name__ == "__main__":
    resposta = input("Digite a resposta da pessoa: ")
    resultado = extrair_turnos(resposta)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))