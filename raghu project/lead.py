import requests

# Your actual OpenRouter API key
api_key = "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"

# API endpoint
url = "https://openrouter.ai/api/v1/chat/completions"

# Headers (including Authorization)
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://openrouter.ai",  # Required for some keys
    "X-Title": "PythonInputChat",
}

# Loop to allow multiple user inputs
while True:
    user_input = input("🧠 You: ")
    
    if user_input.lower() in ["exit", "quit"]:
        print("🔚 Ending the conversation.")
        break

    data = {
        "model": "mistralai/mistral-7b-instruct",  # You can change model here
        "messages": [
            {"role": "user", "content": user_input}
        ]
    }

    # Send the POST request
    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        answer = response.json()["choices"][0]["message"]["content"]
        print(f"🤖 AI: {answer}")
    else:
        print(f"❌ Failed. Status Code: {response.status_code}")
        print("Error:", response.text)
