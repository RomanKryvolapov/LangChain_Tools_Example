import requests
from typing import Dict
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain import hub
from langchain.agents import AgentExecutor, create_react_agent

OPENWEATHER_API_KEY = "..."

@tool(description="Get current weather for a city.")
def get_weather(city: str) -> str:

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric", "lang": "en"}
    r = requests.get(url, params=params, timeout=15)
    if not r.ok:

        return f"error: {r.status_code} {r.text}"

    data: Dict = r.json()

    return f"Weather in {data.get('name', city)}: {data['main']['temp']}°C, {data['weather'][0]['description']}"

llm = ChatOpenAI(
    model="google/gemma-3n-e4b",
    openai_api_base="http://localhost:1234/v1",
    openai_api_key="lm-studio",
    temperature=0,
)

prompt = hub.pull("hwchase17/react")

agent = create_react_agent(llm, tools=[get_weather], prompt=prompt)

executor = AgentExecutor(agent=agent, tools=[get_weather], verbose=True)

print(executor.invoke({"input": "Check weather in London"})["output"])