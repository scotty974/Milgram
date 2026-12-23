from langchain.tools import tool
from langchain_ollama import ChatOllama
from langchain.messages import AnyMessage
from typing_extensions import TypedDict, Annotated
import operator
from langchain.messages import SystemMessage, ToolMessage
from typing import Literal
from langgraph.graph import StateGraph, START, END
from langchain.messages import HumanMessage


#  define tools and models
model = ChatOllama(model="mimo-v2.6:latest")


@tool
def multiply(a:int, b:int)->int:
    """Multiply a and b
    
    args : 
        a : First :int
        b: Second int
    """
    return a*b

@tool
def add(a:int, b:int)->int:
    """Add a and b
    
    args : 
        a : First :int
        b: Second int
    """
    return a+b

tools = [multiply, add]
tools_by_name = {tool.name: tool for tool in tools}

model_with_tools = model.bind_tools(tools)

# define state
# on stocke le message et le nombre d'appelle LLM
class MessageState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls:int


# Define model node
# Le noeud appelle le LLM et décide de quelle outil il appelle
def llm_call(state:dict):
    
    return {
        "messages": [
            model_with_tools.invoke(
                [
                    SystemMessage(
                        content="You are a helpful assistant tasked with performing arithmetic on a set of inputs."
                    )
                ]
                + state["messages"]
            )
        ],
        "llm_calls": state.get('llm_calls', 0) + 1
    }

# Define tool node
# il appelle le tools et return le result
def tool_node(state:dict):
    """Performs the tool call"""
    
    result = []
    for tool_call in state["messages"][-1].tool_calls:
        tool = tools_by_name[tool_call["name"]]
        observation = tool.invoke(tool_call["args"])
        result.append(ToolMessage(observation, tool_call_id=tool_call["id"]))
        
    return {"messages": result}

# Define end logic
# c'est un function de condition qui décide si on arrète la boulce qui dépend de combien de fois le modèle appelle l'outil
def should_continue(state: MessageState) -> Literal["tool_node", END]:
    """Decide if we should continue the loop or stop based upon whether the LLM made a tool call"""

    messages = state["messages"]
    last_message = messages[-1]

    # If the LLM makes a tool call, then perform an action
    if last_message.tool_calls:
        return "tool_node"

    # Otherwise, we stop (reply to the user)
    return END

# Step 7: Build and compile the agent

# Build workflow
agent_builder = StateGraph(MessageState)

# Add nodes
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_node", tool_node)

# Add edges to connect nodes
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    ["tool_node", END]
)
agent_builder.add_edge("tool_node", "llm_call")

# Compile the agent
agent = agent_builder.compile()

messages = [HumanMessage(content="Talk about you")]
messages = agent.invoke({"messages": messages})
for m in messages["messages"]:
    m.pretty_print()