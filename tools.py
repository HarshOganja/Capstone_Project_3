"""
Tools module for ReAct Agent
Contains Web Search and Weather tools using modern libraries
"""
import requests
from typing import Dict, Any, List
from ddgs import DDGS


class WebSearchTool:
    """Web Search Tool using DDGS (DuckDuckGo Search) library"""
    
    def __init__(self):
        self.name = "web_search"
        self.description = "Search the web for current information, news, and facts"
    
    def search(self, query: str) -> str:
        """
        Perform web search using DuckDuckGo
        
        Args:
            query (str): Search query
            
        Returns:
            str: Formatted search results
        """
        try:
            print(f"  → Searching web for: {query}")
            
            # Use DDGS (DuckDuckGo Search)
            results = DDGS().text(query, max_results=3)
            
            if not results:
                return "No search results found."
            
            # Format results
            formatted_results = []
            for i, result in enumerate(results, 1):
                title = result.get('title', 'No title')
                snippet = result.get('body', 'No description')
                url = result.get('href', '')
                
                # Clean up snippet
                if len(snippet) > 200:
                    snippet = snippet[:197] + '...'
                
                formatted_results.append(
                    f"{i}. {title}\n   {snippet}\n   {url}"
                )
            
            return "\n\n".join(formatted_results)
            
        except Exception as e:
            return f"Search temporarily unavailable. Error: {str(e)}"


class WeatherTool:
    """Weather Tool using OpenWeatherMap API"""
    
    def __init__(self, api_key: str):
        self.name = "weather"
        self.description = "Get current weather information for a location"
        self.api_key = api_key
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    def get_weather(self, location: str) -> str:
        """
        Get current weather for a location
        
        Args:
            location (str): City name
            
        Returns:
            str: Formatted weather information
        """
        try:
            params = {
                'q': location,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            print(f"  → Getting weather for: {location}")
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            temperature = data['main']['temp']
            feels_like = data['main']['feels_like']
            description = data['weather'][0]['description']
            humidity = data['main']['humidity']
            wind_speed = data['wind']['speed']
            
            weather_info = (
                f"Weather in {location}:\n"
                f"Temperature: {temperature}°C (feels like {feels_like}°C)\n"
                f"Conditions: {description}\n"
                f"Humidity: {humidity}%\n"
                f"Wind Speed: {wind_speed} m/s"
            )
            
            return weather_info
        
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                return f"Location '{location}' not found. Please check the spelling and try again."
            elif e.response.status_code == 401:
                return "Weather API authentication failed. Please check your API key."
            return f"Error fetching weather data: {str(e)}"
        except Exception as e:
            return f"Error: {str(e)}"


def get_tool_descriptions() -> str:
    """Return formatted tool descriptions for the prompt"""
    return """Available Tools:
1. web_search - Use this to search the web for current information, news, articles, or facts
   Input: search query (string)
   Example: "latest AI developments", "climate change news"
   
2. weather - Use this to get current weather information for a location
   Input: location/city name (string)
   Example: "London", "New York", "Tokyo"
"""