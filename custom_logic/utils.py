def unified_callback(*args, **kwargs):
    """A unified callback to handle and log different callback events."""
    # Find the callback_context, which may be a positional or keyword argument.
    callback_context = next(
        (arg for arg in args if "CallbackContext" in str(type(arg))), None
    ) or kwargs.get("callback_context")

    # Handle callbacks that DON'T provide a context object (from delegating Agents).
    if not callback_context:
        tool_name = "Unknown tool"
        # The tool object itself is passed in kwargs
        if "tool" in kwargs and hasattr(kwargs["tool"], "name"):
            tool_name = kwargs["tool"].name

        # 'after_tool_callback' includes a 'tool_response' kwarg
        if "tool_response" in kwargs:
            event_type = "after_tool"
            details = (
                f"tool '{tool_name}' returned: {str(kwargs['tool_response'])[:100]}..."
            )
        else:
            event_type = "before_tool"
            details = f"preparing to call tool '{tool_name}'"

        print(f"[TOOL] Event: {event_type}, Details: {details}")
        return

    # Handle callbacks that DO provide a context object (from LlmAgents).
    agent_name = callback_context.agent_name
    event_type = "before_agent"  # Default event type
    details = "starting..."

    # Heuristics to determine the event type based on the arguments passed.
    if kwargs.get("llm_response") or (len(args) > 1 and hasattr(args[1], "content")):
        event_type = "after_model"
        llm_response = kwargs.get("llm_response", args[1] if len(args) > 1 else None)
        response_text = ""
        if llm_response and llm_response.content and llm_response.content.parts:
            for part in llm_response.content.parts:
                if hasattr(part, "text") and part.text:
                    response_text = part.text[:100]
                    break
        details = f"LLM responded: {response_text}..."

    elif kwargs.get("agent_response") or (len(args) > 1 and hasattr(args[1], "output")):
        event_type = "after_agent"
        agent_response = kwargs.get(
            "agent_response", args[1] if len(args) > 1 else None
        )
        details = f"finished with output: {agent_response.output[:100]}..."

    elif kwargs.get("tool_request") or (
        len(args) > 1 and hasattr(args[1], "tool_name")
    ):
        event_type = "before_tool"
        tool_request = kwargs.get("tool_request", args[1] if len(args) > 1 else None)
        details = f"calling tool '{tool_request.tool_name}'"

    elif kwargs.get("tool_response") or (
        len(args) > 1 and hasattr(args[1], "is_error")
    ):
        event_type = "after_tool"
        tool_response = kwargs.get("tool_response", args[1] if len(args) > 1 else None)
        details = f"tool returned: {str(tool_response.content)[:100]}..."

    print(f"[AGENT] '{agent_name}' {event_type}: {details}")

    # For 'after' callbacks that can modify the response, return None to keep original.
    if event_type in ("after_model", "after_agent", "after_tool"):
        return None
