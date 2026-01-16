"""
ReAct Agent module
Implements the reasoning and decision-making logic with improved error handling
"""
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from typing import Dict, Any, Optional
import re


class ReActAgent:
    """ReAct Agent that reasons and acts using LLM and tools"""
    
    def __init__(self, llm, tools: Dict[str, Any]):
        self.llm = llm
        self.tools = tools
        self.conversation_history = []
        
        # Define the ReAct prompt template
        self.prompt_template = PromptTemplate(
            input_variables=["query", "tool_descriptions", "history"],
            template="""You are a helpful AI assistant that can either answer directly or use tools.

{tool_descriptions}

Instructions:
- If you can answer the question directly without tools, respond with: Final Answer: [your answer]
- If you need to use a tool, respond with:
  Thought: [your reasoning about why you need this tool]
  Action: [tool_name]
  Action Input: [input for the tool]
  
- After receiving tool output (Observation), you can either:
  1. Use another tool if needed
  2. Provide the Final Answer based on the observation

- IMPORTANT: If a tool returns an error, limited results, or you've already tried it:
  * DO NOT retry the same action
  * Either provide a Final Answer based on what you know
  * Or acknowledge the limitation in your Final Answer
  
- Always be helpful and provide the best answer you can, even if tool results are limited

Conversation History:
{history}

Current Question: {query}

Response:"""
        )
    
    def parse_action(self, text: str) -> Optional[Dict[str, str]]:
        """
        Parse the agent's response to extract action and input
        
        Returns:
            Dict with 'action' and 'action_input' or None if Final Answer
        """
        # Check for Final Answer
        if "Final Answer:" in text:
            return None
        
        # Extract Thought, Action, and Action Input
        action_match = re.search(r'Action:\s*([\w_]+)', text)
        input_match = re.search(r'Action Input:\s*(.+?)(?=\n|$)', text, re.DOTALL)
        
        if action_match and input_match:
            return {
                'action': action_match.group(1).strip(),
                'action_input': input_match.group(1).strip()
            }
        
        return None
    
    def extract_final_answer(self, text: str) -> str:
        """Extract the final answer from agent response"""
        match = re.search(r'Final Answer:\s*(.+)', text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return text.strip()
    
    def run(self, query: str, max_iterations: int = 5) -> str:
        """
        Run the ReAct agent loop
        
        Args:
            query (str): User query
            max_iterations (int): Maximum number of iterations
            
        Returns:
            str: Final answer
        """
        from tools import get_tool_descriptions
        
        tool_descriptions = get_tool_descriptions()
        history = "\n".join(self.conversation_history[-6:]) if self.conversation_history else "None"
        
        iteration = 0
        current_query = query
        action_attempts = {}
        
        print(f"\n{'='*70}")
        print(f"Query: {query}")
        print(f"{'='*70}\n")
        
        while iteration < max_iterations:
            iteration += 1
            
            # Get agent's decision
            prompt = self.prompt_template.format(
                query=current_query,
                tool_descriptions=tool_descriptions,
                history=history
            )
            
            try:
                response = self.llm.invoke(prompt)
                agent_response = response.content
            except Exception as e:
                print(f"Error: {e}")
                return "I apologize, but I encountered an error processing your request. Please try again."
            
            # Check if agent provided final answer
            if "Final Answer:" in agent_response:
                final_answer = self.extract_final_answer(agent_response)
                
                # Update conversation history
                self.conversation_history.append(f"Q: {query}")
                self.conversation_history.append(f"A: {final_answer}")
                
                print(f"\n{'='*70}")
                print(f"Answer: {final_answer}")
                print(f"{'='*70}\n")
                
                return final_answer
            
            # Parse action
            action_dict = self.parse_action(agent_response)
            
            if action_dict is None:
                # No clear action found, treat as final answer
                final_answer = agent_response.strip()
                self.conversation_history.append(f"Q: {query}")
                self.conversation_history.append(f"A: {final_answer}")
                
                print(f"\n{'='*70}")
                print(f"Answer: {final_answer}")
                print(f"{'='*70}\n")
                
                return final_answer
            
            # Execute tool
            action = action_dict['action']
            action_input = action_dict['action_input']
            
            # Track action attempts to prevent infinite loops
            action_key = f"{action}:{action_input}"
            action_attempts[action_key] = action_attempts.get(action_key, 0) + 1
            
            # If same action attempted multiple times, force final answer
            if action_attempts[action_key] >= 2:
                print(f"⚠ Tool '{action}' already attempted. Moving to final answer...\n")
                current_query = f"{query}\n\nNote: Unable to use {action} tool again. Please provide your best answer based on available information or your knowledge."
                continue
            
            print(f"→ Using: {action}")
            
            # Execute the tool
            if action not in self.tools:
                observation = f"Error: Tool '{action}' not found. Available tools: {', '.join(self.tools.keys())}"
                print(f"{observation}\n")
            else:
                tool = self.tools[action]
                try:
                    if action == 'web_search':
                        observation = tool.search(action_input)
                    elif action == 'weather':
                        observation = tool.get_weather(action_input)
                    else:
                        observation = "Tool execution not implemented"
                    
                except Exception as e:
                    observation = f"Error executing {action} tool: {str(e)}"
                    print(f"{observation}\n")
            
            # Update query with observation for next iteration
            current_query = f"{query}\n\nObservation from {action} tool:\n{observation}\n\nBased on this observation, provide your final answer."
        
        # Max iterations reached
        final_msg = "I apologize, but I couldn't complete the task within the allowed steps. Based on what I found, I can tell you that I attempted to help with your query but encountered limitations."
        
        print(f"\n{'='*70}")
        print(f"⚠ Max iterations reached")
        print(f"{'='*70}\n")
        
        return final_msg