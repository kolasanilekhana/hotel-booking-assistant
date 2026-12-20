import os
MODEL = os.getenv("MODEL", "claude-sonnet-5-5")

def complete(system, prompt, max_tokens=300):
    """Returns model text, or None when ANTHROPIC_API_KEY is not set (rule-based fallback is used)."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        return None
    import anthropic
    r = anthropic.Anthropic().messages.create(model=MODEL, max_tokens=max_tokens, system=system,
                                              messages=[{"role": "user", "content": prompt}])
    return r.content[0].text
