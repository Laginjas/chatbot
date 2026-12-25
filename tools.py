from langchain.tools import tool
from langchain_tavily import TavilySearch
from dotenv import load_dotenv
from rag import get_retriever

import requests
import math
import os

load_dotenv()

tavily = TavilySearch(
    max_results=5,
    topic="general",
    search_depth='advanced'
)

@tool
def search_tool(query: str) -> str:
    """
    Search the internet for latest news and current information.

    Args:
        query: Specific search keywords or question.
    """
    result = tavily.invoke({"query": query})
    return str(result)

@tool
def calculator_tool(expression : str) -> str:
    """
    Useful for simple math calculations.
    Input should be a valid math expression in python.
    Args : 
        expression : mathematical expression executed in python.
        Example : 2+2, math.sqrt(16), 10*5
    """

    try :
        allowed = {
            "math" : math,
            "abs" : abs,
            "round" : round,
            "min" : min,
            "max" : max,
            "sum" : sum
        }

        result = eval(expression, {"__builtins__" : {}}, allowed)
        return str(result)
    
    except Exception as e:
        return f"Calculation error : {str(e)}"

@tool
def get_weather_openweather(city: str) -> str:
    """
    Getting current weather on given city using OpenWeather API
    Example input : "Surabaya" or "New York"
    Args : 
        city : The city whom the weather is asked.
        Example : New york
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return "Error: OPENWEATHER_API_KEY is not in environment variable."

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        response = requests.get(
            url,
            params={
                "q": city,
                "appid": api_key,
                "units": "metric",
                "lang": "en",
            },
            timeout=10,
        )
        data = response.json()

        if response.status_code != 200:
            return f"Error OpenWeatherMap: {data.get('message', 'City not found')}"

        desc = data["weather"][0]["description"]
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        city_name = data["name"]

        return (
            f"Weather in {city_name}: {desc}, temperature {temp}°C "
            f"(Feels like {feels_like}°C), Humidity {humidity}%."
        )
    except Exception as e:
        return f"Fail getting weather for '{city}': {str(e)}"

@tool
def rag_tool(query : str) -> str:
    """
    Retrieve relevant information from the PDF document.
    Use this tool when the user asks questions that may be answered using the stored PDF documents.
    
    Args : 
        query: The question or query used to retrieve the PDF content.
    
    """
    retriever = get_retriever()
    documents = retriever.invoke(query)

    if not documents:
        return "No relevant information was found in the PDF"

    formatted_documents = []

    for index, document in enumerate(documents, start=1):
        source = document.metadata.get("source", "Unknown source")
        page = document.metadata.get("page", "Unknow page")

        formatted_documents.append(
            f"Document ${index}\n"
            f"Source : ${source}\n"
            f"Page : ${page}\n\n"
            f"Content : \n${document.page_content}"
        )

    return "\n\n".join(formatted_documents)

if (__name__ == "__main__"):
    #Testing code
    pass