import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def initialize_gemini():
    """Initialize Gemini AI client"""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is required")
    
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-pro')

def generate_strategy_code(description):
    """
    Generate trading strategy code using Gemini AI
    """
    try:
        model = initialize_gemini()
        
        prompt = f"""
        Generate a Python trading strategy using the backtrader framework based on this description:
        "{description}"
        
        Requirements:
        - Use backtrader framework
        - Include proper imports
        - Implement a complete strategy class
        - Include buy/sell logic
        - Add comments explaining the strategy
        - Make it production-ready
        
        Return only the Python code without any explanations.
        """
        
        response = model.generate_content(prompt)
        return response.text.strip()
    
    except Exception as e:
        # Fallback to template strategy if AI service fails
        return generate_template_strategy(description)

def generate_template_strategy(description):
    """
    Generate a template strategy when AI service is unavailable
    """
    template = f'''
import backtrader as bt

class GeneratedStrategy(bt.Strategy):
    """
    Auto-generated strategy based on: {description}
    """
    
    def __init__(self):
        # Add indicators here
        self.sma_fast = bt.indicators.SMA(self.data.close, period=10)
        self.sma_slow = bt.indicators.SMA(self.data.close, period=30)
        self.rsi = bt.indicators.RSI(self.data.close, period=14)
        
    def next(self):
        # Implement trading logic here
        if not self.position:
            # Buy condition
            if self.sma_fast[0] > self.sma_slow[0] and self.rsi[0] < 70:
                self.buy()
        else:
            # Sell condition
            if self.sma_fast[0] < self.sma_slow[0] or self.rsi[0] > 70:
                self.sell()
    '''
    return template

def analyze_market_with_ai(market_data):
    """
    Analyze market data using AI
    """
    try:
        model = initialize_gemini()
        
        prompt = f"""
        Analyze this market data and provide insights:
        {market_data}
        
        Provide:
        1. Market trend analysis
        2. Key support and resistance levels
        3. Trading recommendations
        4. Risk assessment
        
        Keep the response concise and actionable.
        """
        
        response = model.generate_content(prompt)
        return response.text.strip()
    
    except Exception as e:
        return "AI analysis unavailable. Please check your API configuration."

def optimize_strategy_with_ai(strategy_code, performance_data):
    """
    Optimize trading strategy using AI
    """
    try:
        model = initialize_gemini()
        
        prompt = f"""
        Optimize this trading strategy based on performance data:
        
        Strategy Code:
        {strategy_code}
        
        Performance Data:
        {performance_data}
        
        Provide optimized code with improvements for:
        - Better risk management
        - Improved entry/exit conditions
        - Enhanced performance metrics
        
        Return only the optimized Python code.
        """
        
        response = model.generate_content(prompt)
        return response.text.strip()
    
    except Exception as e:
        return strategy_code  # Return original if optimization fails
