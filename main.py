from agents import Agent, Runner, InputGuardrailTripwireTriggered, input_guardrail, GuardrailFunctionOutput, TResponseInputItem
from pydantic import BaseModel
import asyncio
from connect import config

# ✅ Output schema for SymptomChecker
class class_timing(BaseModel):
    isClassTiming: bool
    reason: str

# ✅ SymptomChecker agent
teacher = Agent(
    name="teacher agent",
    instructions=("you are a teacher agent"),
    output_type=class_timing
)

# ✅ Guardrail using symptom_checker
@input_guardrail
async def teacher_guardrail(ctx, agent: Agent, input: str | list[TResponseInputItem]) -> GuardrailFunctionOutput:
    result = await Runner.run(teacher, input, run_config=config,context=ctx)
    output: class_timing = result.final_output
    print("Output:", output)

    return GuardrailFunctionOutput(
        output_info=output,
        tripwire_triggered=output.isClassTiming
    )

# ✅ Main health agent
admin_agent = Agent(
    name="admin-agent",
    instructions="You are an admin agent ,you help student for every reason .",
    input_guardrails=[teacher_guardrail],
)

# ✅ Main runner
async def main():
    try:
        result = await Runner.run(admin_agent, "I have to change my class timing.", run_config=config)
        print("✅ Agent Response:", result.final_output)
    except InputGuardrailTripwireTriggered:
        print("\033[91m Guardrail Triggered: I don't change your class timing\033[0m")

if __name__ == "__main__":
    asyncio.run(main())

