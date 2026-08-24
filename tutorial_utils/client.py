"""A single Claude client wrapper shared by every notebook in the tutorial.

The notebooks target three different ways of calling Claude:

* ``anthropic``         - the Anthropic first-party API (``anthropic.Anthropic``)
* ``bedrock_anthropic`` - Amazon Bedrock via ``anthropic.AnthropicBedrock``
* ``bedrock_boto3``     - Amazon Bedrock via ``boto3``'s ``bedrock-runtime``

``ClaudeClient`` exposes one ``get_completion`` signature across all three so
the lesson cells are identical no matter which track a reader follows.
"""

import json

ANTHROPIC = "anthropic"
BEDROCK_ANTHROPIC = "bedrock_anthropic"
BEDROCK_BOTO3 = "bedrock_boto3"

DEFAULT_MAX_TOKENS = 2000
DEFAULT_TEMPERATURE = 0.0


def build_messages(prompt, prefill=""):
    """Turn a prompt (string or message list) plus an optional prefill into messages."""
    messages = list(prompt) if isinstance(prompt, list) else [{"role": "user", "content": prompt}]
    if prefill:
        messages = messages + [{"role": "assistant", "content": prefill}]
    return messages


class ClaudeClient:
    """Creates the underlying SDK client and normalizes completion calls."""

    def __init__(
        self,
        model,
        api_key=None,
        aws_region=None,
        backend=None,
        max_tokens=DEFAULT_MAX_TOKENS,
        temperature=DEFAULT_TEMPERATURE,
    ):
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.backend = backend or (ANTHROPIC if api_key else BEDROCK_ANTHROPIC)

        if self.backend == ANTHROPIC:
            import anthropic

            self.client = anthropic.Anthropic(api_key=api_key)
        elif self.backend == BEDROCK_ANTHROPIC:
            from anthropic import AnthropicBedrock

            self.client = AnthropicBedrock(aws_region=aws_region)
        elif self.backend == BEDROCK_BOTO3:
            import boto3

            self.client = boto3.client("bedrock-runtime", region_name=aws_region)
        else:
            raise ValueError(f"Unknown backend: {self.backend}")

    def get_completion(
        self,
        prompt,
        system_prompt="",
        prefill="",
        model=None,
        max_tokens=None,
        temperature=None,
        stop_sequences=None,
    ):
        """Return Claude's text response for a prompt string or a list of messages."""
        model = model or self.model
        max_tokens = self.max_tokens if max_tokens is None else max_tokens
        temperature = self.temperature if temperature is None else temperature
        messages = build_messages(prompt, prefill)

        params = {
            "max_tokens": max_tokens,
            "messages": messages,
            "temperature": temperature,
            "system": system_prompt,
        }
        if stop_sequences is not None:
            params["stop_sequences"] = stop_sequences

        if self.backend == BEDROCK_BOTO3:
            body = json.dumps(dict(params, anthropic_version="", top_p=1))
            response = self.client.invoke_model(body=body, modelId=model)
            response_body = json.loads(response.get("body").read())
            return response_body.get("content")[0].get("text")

        message = self.client.messages.create(model=model, **params)
        return message.content[0].text
