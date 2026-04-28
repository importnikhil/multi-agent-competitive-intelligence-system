import time
from datetime import datetime
from typing import Callable

from src.schemas import CIState, AgentResult


def add_log(state: CIState, message: str) -> CIState:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {message}"
    state.logs.append(log_message)
    print(log_message)
    return state


def timed_agent_run(agent_function: Callable, state: CIState, agent_name: str) -> AgentResult:
    start_time = time.time()
    add_log(state, f"{agent_name} started.")

    try:
        result = agent_function(state)
        runtime = round(time.time() - start_time, 2)
        result.runtime_seconds = runtime
        add_log(state, f"{agent_name} completed in {runtime} seconds.")
        return result

    except Exception as error:
        runtime = round(time.time() - start_time, 2)
        add_log(state, f"{agent_name} failed after {runtime} seconds. Error: {str(error)}")

        return AgentResult(
            agent_name=agent_name,
            status="failed",
            error_message=str(error),
            runtime_seconds=runtime,
            confidence=0.0
        )


def execute_with_retry_and_fallback(
    state: CIState,
    agent_function: Callable,
    agent_name: str,
    fallback_function: Callable = None,
    max_retries: int = 3
) -> AgentResult:

    for attempt in range(1, max_retries + 1):
        add_log(state, f"{agent_name}: Attempt {attempt} of {max_retries}")

        result = timed_agent_run(agent_function, state, agent_name)

        if result.status == "success":
            return result

        add_log(
            state,
            f"{agent_name} failed on attempt {attempt}. Reason: {result.error_message}"
        )

    add_log(state, f"{agent_name} failed after {max_retries} retries.")

    if fallback_function:
        add_log(state, f"{agent_name}: Triggering fallback strategy.")

        return timed_agent_run(
            fallback_function,
            state,
            f"{agent_name} Fallback"
        )

    return AgentResult(
        agent_name=agent_name,
        status="failed",
        error_message=f"{agent_name} failed after retries and no fallback available.",
        confidence=0.0
    )