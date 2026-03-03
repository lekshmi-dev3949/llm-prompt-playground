import  os
import yaml
import json
from dotenv import load_dotenv
from rich.console import Console
from rich.prompt import Prompt
from datetime import datetime
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


if not os.getenv("GEMINI_API_KEY"):
    raise ValueError("GEMINI_API_KEY not found in environment variables")

console = Console()


def load_config():
    with open("configs/settings.yaml", 'r') as f:
        return  yaml.safe_load(f)

def get_prompts():
    system_prompt = Prompt.ask("[bold cyan]System Prompt[/]")
    user_prompt = Prompt.ask("[bold green]User Prompt[/]")
    return  system_prompt, user_prompt

def load_templates():
    with open("prompts/templates.yaml", "r") as f:
        return yaml.safe_load(f)

def select_template():
    templates = load_templates()
    console.print("\n[bold yellow]Available Prompt Templates:[/]\n")

    keys = list(templates.keys())
    for i, key in enumerate(keys, start=1):
        console.print(f"{i}. {key} - {templates[key]['description']}")

    choice = int(Prompt.ask("\nSelect template number"))
    selected_key = keys[choice - 1]

    return templates[selected_key]["system"], selected_key

def stream_llm(system_prompt, user_prompt, config):
    # response_text = ""
    # print("MODEL BEING USED:", config["model"])

    full_prompt = f"{system_prompt}\n\n{user_prompt}"
    # Initialize model with the System Prompt specifically
    # model = types.GenerativeModel(
    #     model_name=config["model"],
    #     system_instruction=system_prompt
    # )


    response = client.models.generate_content(
        model=config["model"],
        contents=full_prompt,
        config={
            "temperature": float(config["temperature"]),
            "max_output_tokens": int(config["max_tokens"]),
        }
    )

    # for chunk in response:
    #     if hasattr(chunk, "text") and chunk.text:
    #         print(chunk.text, end="", flush=True)
    #         response_text += chunk.text
    # # for chunk in response:
    # #     if chunk.text:
    # #         print(chunk.text, end="", flush=True)
    # #         response_text += chunk.text
    # print("\n\nFINAL RESPONSE LENGTH:", len(response_text))
    # print()
    # return response_text

    final_text = response.text
    print("\nFINAL RESPONSE LENGTH:",len(final_text))
    print(final_text)
    return final_text

# def stream_llm(system_prompt, user_prompt, config):
#     response_text = ""
#     prompt_text = f"{system_prompt}\n\n{user_prompt}"
#
#     model = types.GenerativeModel(config["model"])
#
#     response = model.generate_content(
#         prompt_text,
#         stream=True,
#         generation_config={
#             "temperature": config["temperature"],
#             "max_output_tokens": config["max_tokens"]
#         }
#     )
#
#     for chunk in response:
#         if chunk.text:
#             print(chunk.text, end="", flush=True)
#             response_text += chunk.text
#
#     print()
#     return response_text

def save_history(system_prompt, user_prompt, response):
    record = {
        "timestamp": datetime.utcnow().isoformat(),
        "system": system_prompt,
        "user": user_prompt,
        "response": response
    }

    path = "prompts/history.json"
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = []
    else:
        data = []

    data.append(record)

    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def main():
    config = load_config()
    # print(config)
    #system_prompt, user_prompt = get_prompts()
    system_prompt, template_name = select_template()
    # user_prompt = Prompt.ask("[bold cyan]User Prompt[/]")
    console.print("[bold cyan]Enter User Prompt (finish with empty line):[/]")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    user_prompt = "\n".join(lines)
    print("\nDEBUG FULL PROMPT:\n")
    print(system_prompt)
    print("-----")
    print(user_prompt)
    print("\nEND DEBUG\n")
    # print("\nSystem:", system_prompt)
    # print(f"\nUsing Template: {template_name}")
    # print("User:", user_prompt)

    response = stream_llm(system_prompt, user_prompt, config)
    save_history(system_prompt, user_prompt, response)
    console.print("[bold green]Saved to history ✔[/]")

if __name__ == "__main__":
    main()