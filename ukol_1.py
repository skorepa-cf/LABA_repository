import os
import json
from openai import OpenAI

# 1. Definice realne Python funkce pro LLM
def spocitej_obsah_obdelniku(a: float, b: float) -> float:
    return a * b
def spocitej_obsah_trojuhelniku(a: float, b: float) -> float:
    return (a * b)/2

# 2. Inicializace OpenAI klienta
client = OpenAI()

#uzivatelsky_dotaz = "Obsah ctverce 30 x 40?"
#uzivatelsky_dotaz = "Obvod ctverce 30 x 40?"
#uzivatelsky_dotaz = "Delka prepony trojuhelniku s odvesnami 30 x 40?"
uzivatelsky_dotaz = "Obsah trojuhelniku s odvesnami 30 x 40?"
print(f"Uzivatel: {uzivatelsky_dotaz}")

# 3. Definice nastroje ve formatu JSON schematu OpenAI
tools = [
    {
        "type": "function",
        "function": {
            "name": "spocitej_obsah_obdelniku",
            "description": "Vypocte obsah ctverce nebo obdelniku.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "Prvni strana"},
                    "b": {"type": "number", "description": "Druha strana"}
                },
                "required": ["a", "b"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spocitej_obsah_trojuhelniku",
            "description": "Vypocte obsah pravouhleho trojuhelniku.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "Prvni strana"},
                    "b": {"type": "number", "description": "Druha strana"}
                },
                "required": ["a", "b"]
            }
        }
    }
]

# Inicializace historie zprav
messages = [
    {"role": "user", "content": uzivatelsky_dotaz}
]

# Prvni volani modelu s predanymi nastroji (1..x)
response = client.chat.completions.create(
    model="gpt-4o-mini",  
    messages=messages,
    tools=tools,
    tool_choice="auto"
)

response_message = response.choices[0].message
tool_calls = response_message.tool_calls

# 4. Kontrola, zda model vyzaduje zavolani funkce
if tool_calls:
    # Pridame odpoved modelu do historie zprav
    messages.append(response_message)
    
    for tool_call in tool_calls:
        print(f" Model se rozhodl zavolat funkci: '{tool_call.function.name}' ")
        
        if tool_call.function.name == "spocitej_obsah_obdelniku":
            # Parsovani argumentu, ktere model poslal jako JSON string
            arguments = json.loads(tool_call.function.arguments)
            print(f"   S argumenty: {arguments}")
            
            # Spusteni realne Python funkce z bodu 1.
            vysledek_funkce = spocitej_obsah_obdelniku(
                a=arguments.get("a"),
                b=arguments.get("b")
            )
            print(f" Vysledek nasi funkce: {vysledek_funkce}")
            
            # Pridani vysledku realne funkce do historie zprav pro OpenAI
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_call.function.name,
                "content": str(vysledek_funkce)
            })
            
        if tool_call.function.name == "spocitej_obsah_trojuhelniku":
            # Parsovani argumentu, ktere model poslal jako JSON string
            arguments = json.loads(tool_call.function.arguments)
            print(f"   S argumenty: {arguments}")

            # Spusteni realne Python funkce z bodu 1.
            vysledek_funkce = spocitej_obsah_trojuhelniku(
                a=arguments.get("a"),
                b=arguments.get("b")
            )
            print(f" Vysledek nasi funkce: {vysledek_funkce}")

            # Pridani vysledku realne funkce do historie zprav pro OpenAI
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_call.function.name,
                "content": str(vysledek_funkce)
            })
    # 5. Druhe volani modelu s kompletni historii zprav (i s vysledkem funkce)
    finalni_response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )
    
    print(f"Konecna odpoved LLM: {finalni_response.choices[0].message.content}")
else:
    # Pokud by model k vyreseni dotazu funkci nepotreboval
    print(f"Odpoved LLM (bez pouziti nastroje): {response_message.content}")
