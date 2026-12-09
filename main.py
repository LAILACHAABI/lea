from dotenv import load_dotenv
from openai import OpenAI
import os
import json
from tools import get_current_time, get_weather, read_file
#from retriever import retrieve
from semantic_search import retrieve, retrieve_top_k
import arabic_reshaper
from bidi.algorithm import get_display
# add spinner
from rich.console import Console

#innitilize rich coonsole
console = Console()

# Lecture des valeurs du fichier .env
load_dotenv()

#create the client
client = OpenAI(
base_url = os.getenv("BASE_URL"),
api_key = os.getenv("API_KEY")

)

print("="*40)
print("Welcome to Lea AI Agent")
print("="*40)


#preparing the conversation history 
#You are Lea Agent. Always respond in French. "
messages = [
    {
        "role": "system",
        "content": (
            "You are Lea Agent. "
            "When the user asks a question that may be answered "
            "using the local knowledge base, use the retrieve tool. "
            "If relevant information is found in the knowledge base, "
            "prioritize that information when generating your answer. "
            "If the knowledge base does not contain relevant information, "
            "or the retrieved information is insufficient, "
            "use your own general knowledge to answer the question. "
            "Never invent information about company policies, "
            "internal documents, or other private information. "
            "If you are uncertain about an answer, "
            "clearly communicate your uncertainty. "
            "Provide clear, accurate, and helpful responses."
        )
    }
]

# preparing the tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get current time in Paris France",
            "parameters"  : {
                "type": "object",
                "properties":{},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather in a city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name, e.g. Paris"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": (
                "Read the content of a local text or markdown "
                "file from the documents folder. "
                "Use when the user asks to read, explain, "
                "analyze, or summarize a file."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": (
                            "Name of the file to read, "
                            "for example article.txt"
                        )
                    }
                },
                "required": ["filename"]
            }
        }
    }
    ,
    {
        "type": "function",
        "function": {
            "name": "retrieve_top_k",
            "description": (
                "Search the local knowledge base for information "
                "relevant to the user's question. "
                "Use when the user asks about information "
                "stored in the knowledge documents, including"
                "company policies, python, and machine learnning."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": (
                            "the user's question to search for "
                            "in the konwledge base"
                        )
                    }
                },
                "required": ["question"]
            }
        }
    }
]



while True:
    user_message = input("You:") 
    # add the usser message to the conversation history 
    messages.append( {
            "role": "user",
            "content": user_message
            })

    if user_message.lower() == '/exit':
        print("Lea: see you later!")
        break
    #send the request to the model
    with console.status("[bold cyan]Lea is thinking...", spinner="dots"):
        response = client.chat.completions.create(
            model = os.getenv("MODEL"),
            messages= messages,
            tools= tools
        )
    #add the response to th conversation history 
    assistant_message= response.choices[0].message
    messages.append(assistant_message.model_dump(exclude_none=True))

    if assistant_message.tool_calls:
        for tool_call in assistant_message.tool_calls:
            function_name = tool_call.function.name
            print(f"TOOL CALL  {function_name}")
            if  function_name == "get_current_time":
                result  = get_current_time()
            elif function_name == "get_weather":
                args = json.loads(tool_call.function.arguments or "{}")
                result = get_weather(args.get("city", ""))
            elif function_name == "read_file":
                try:
                    args = json.loads(tool_call.function.arguments or "{}")
                    result = read_file(args.get("filename", ""))
                except (ValueError, KeyError, TypeError) as e:
                    result = f"Error Reading file: {e}"

            elif function_name == "retrieve_top_k":
                try:
                    args = json.loads(tool_call.function.arguments or "{}")
                    filename, content = retrieve_top_k(args["question"])
                    if filename:
                        print(f"Source: {filename}")
                        result = f"Source: {filename}\n\nContent: {content}"
                    else:
                        print("No relevant information found in the knowldge base")
                        result = "No relevant information found in the knowldge base"  
                except (ValueError, KeyError, TypeError) as e:
                    result = f"Error retriving infomration: {e}"


            else:
                result = f"Unknown tool: {function_name}"    
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            }) 
        with console.status("[bold cyan]Lea is thinking...", spinner="dots"):    
            final_response = client.chat.completions.create(
                model = os.getenv("MODEL"),
                messages= messages,
                tools= tools
            ) 
        final_message = final_response.choices[0].message    
        messages.append(final_message.model_dump(exclude_none=True))  
        print("Lea: ", final_message.content) 

    else:
        print("Lea: ", assistant_message.content)





