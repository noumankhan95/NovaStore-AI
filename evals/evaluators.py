from schemas.schema import LLMJudgeResponse
from langchain_openai import ChatOpenAI
from rag.prompts import LLM_JUDGE_PROMPT
llm=ChatOpenAI(model="gpt-4.1-mini",temperature=0).with_structured_output(LLMJudgeResponse)
def pause_correct(outputs, reference_outputs):
    return outputs["paused"] == reference_outputs["should_pause"]


def tool_correct(outputs, reference_outputs):
    expected_tool = reference_outputs["expected_tool"]
    tools_called = outputs["tools_called"]
    if expected_tool is None and tools_called == []:
        return True
    if expected_tool in tools_called:
        return True
    return False


def category_correct(outputs, reference_outputs):
    expected_category = reference_outputs["expected_category"]
    if expected_category is None:
        return True
    return outputs["category"] == expected_category


def source_correct(outputs, reference_outputs):
    expected_source = reference_outputs["expected_source"]
    if expected_source is None:
        return True
    if outputs["sources"] is None or len(outputs["sources"]) == 0:
        return False
    for source in outputs["sources"]:
        if expected_source in source:
            return True
    return False


async def answer_correct(inputs,outputs,reference_outputs):
   
    if reference_outputs["reference_answer"] is None:
        return True

    if outputs["answer"] is None:
        return False

    result = await llm.ainvoke([
    {"role": "system", "content": LLM_JUDGE_PROMPT},
    {"role": "user", "content": f"QUESTION: {inputs['question']}\n\nREFERENCE: {reference_outputs['reference_answer']}\n\nANSWER: {outputs['answer']}"},
    ])
    return {
        "key": "answer_correct",
        "score": result.correct, # type: ignore
        "comment": result.reasoning, # type: ignore
    }