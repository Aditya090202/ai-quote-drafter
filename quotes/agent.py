"""The PydanticAI quote agent. YOU build this on Day 1 (D1-5).

Tests must never call OpenAI: use agent.override(model=TestModel()) or FunctionModel
(pydantic_ai.models.test / pydantic_ai.models.function).
"""

# TODO(D1-5) build the agent:
#   - Agent(settings.QUOTE_MODEL, output_type=QuoteDraft, deps_type=<your deps dataclass>,
#           instructions=..., retries=settings.QUOTE_MODEL_RETRIES, defer_model_check=True)
#     defer_model_check means importing this module doesn't need OPENAI_API_KEY.
#   - deps: the business's price book codes (and anything else the validator needs)
#   - instructions: you are drafting for ONE business; use only codes from the price book;
#     copy this business's habits from the example quotes (fees, minimums, add-ons);
#     ask a question instead of guessing when a size is missing
#   - @agent.output_validator: raise ModelRetry("unknown code X; valid codes: ...") for a code
#     not in the price book. The model sees the message and tries again.
#   - build_prompt(job_text, examples, price_book) -> str: the job, the k example quotes
#     (job text + lines + total), and the price book (code, name, unit; prices are optional:
#     decide and explain why)
#   - model_settings={"timeout": settings.QUOTE_MODEL_TIMEOUT_S}
#   Note: gpt-5.x models are reasoning models and may reject `temperature`.
