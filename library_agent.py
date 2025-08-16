from agents import Agent, Runner,  ModelSettings, RunConfig,RunContextWrapper, GuardrailFunctionOutput, AsyncOpenAI, OpenAIChatCompletionsModel, function_tool, input_guardrail
import os
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

# check user identity
class CheckBooksAvailability(BaseModel):
    name: str
    id: int
    

class Guardrail_output(BaseModel) :
    is_not_books_related: bool
       
# check user identity
def check_user(ctx: RunContextWrapper[CheckBooksAvailability], agent: Agent) -> bool:
    
    if ctx.context.name == "Sher khan" and ctx.context.pin == 1234:
        
       return True
    else:
        return False
    
@function_tool(is_enabled=check_user)
def search_books(query: str):
    """ Returns if the book exists in the library """
    books = {
        "python 101": 5,
        "data science handbook": 2,
        "machine learning": 0,
        "deep learning": 3,
    }
    if query in books:
        return f"{query} is available with {books[query]} copies."

    return f"{query} is not available in the library."

# library timings tool
@function_tool
def library_timings():
    """Return library working hours."""
    return " Library is open from 9 AM to 6 PM, Monday to Saturday."

# checking user input
guardrail_agent = Agent(
    name="Guadrail Agent",
    instructions="You are an agent you check if user asking you books related queries ",
    output_type= Guardrail_output
)
@input_guardrail
async def check_books_related(ctx: RunContextWrapper[None], agent: Agent, input:str)->GuardrailFunctionOutput:
    result = await Runner.run(guardrail_agent, input, context=ctx.context)
    return GuardrailFunctionOutput(
        output_info= result.final_output,
    tripwire_triggered=result.final_output.is_not_books_related
        )

# dynamic instruction
def dynamic_instruction(ctx: RunContextWrapper[CheckBooksAvailability], agent: Agent):
    return f"Hello {ctx.context.name}, I am your Library Assistant."

#Main library agent
library_agent = Agent(
    name="Library Agent",
    instructions="You are an agent that helps users find and manage library books. You can search books in the library using search books tool and library timings tool, check availability, and assist with borrowing processes.",
    tools=[search_books, library_timings],
    input_guardrails= [check_books_related, dynamic_instruction],
    model_settings= ModelSettings(
        temperature=0.2,
        max_tokens=1000,
    )
)
# user info 
user_context= CheckBooksAvailability(name="Sher Khan", id=1234)

result = Runner.run_sync(
    library_agent,
    input="is 'python 101' available in the library?",
)

print(result.final_output)