from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Protocol

import requests

from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMStepRun import LLMStepRunStatus


@dataclass
class LLMProviderResult:
    status: LLMStepRunStatus
    payload: dict[str, Any]
    score: float | None = None
    summary: str | None = None
    structured_output: dict[str, Any] | None = None
    derived_variables: dict[str, Any] | None = None
    error_message: str | None = None


class LLMProvider(Protocol):
    provider_name: str

    def execute(
        self,
        criterion: LLMCriterion,
        context: dict[str, Any],
    ) -> LLMProviderResult:
        ...


@dataclass(frozen=True)
class GeminiProviderConfig:
    api_key: str | None
    model: str
    endpoint: str
    timeout_seconds: int
    retry_count: int

    @classmethod
    def from_env(cls) -> "GeminiProviderConfig":
        return cls(
            api_key=_read_non_empty_env("GEMINI_API_KEY"),
            model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
            endpoint=os.getenv(
                "GEMINI_API_URL",
                "https://generativelanguage.googleapis.com/v1beta/interactions",
            ),
            timeout_seconds=int(os.getenv("GEMINI_TIMEOUT_SECONDS", "60")),
            retry_count=int(os.getenv("GEMINI_RETRY_COUNT", "1")),
        )


class GeminiPlaceholderProvider:
    provider_name = "gemini"

    def execute(
        self,
        criterion: LLMCriterion,
        context: dict[str, Any],
    ) -> LLMProviderResult:
        missing_input_keys = context.get("missing_input_keys", [])

        return LLMProviderResult(
            status=LLMStepRunStatus.NOT_CONFIGURED,
            payload={
                "status": "not_configured",
                "criteria_code": criterion.code,
                "missing_input_keys": missing_input_keys,
                "reason": "Gemini provider is not configured in this slice.",
            },
            summary="Gemini provider is not configured yet.",
            structured_output=None,
            derived_variables={},
        )


class GeminiAPIProvider:
    provider_name = "gemini"

    def __init__(
        self,
        config: GeminiProviderConfig | None = None,
    ) -> None:
        self.config = config or GeminiProviderConfig.from_env()

    def execute(
        self,
        criterion: LLMCriterion,
        context: dict[str, Any],
    ) -> LLMProviderResult:
        if not self.config.api_key:
            return GeminiPlaceholderProvider().execute(
                criterion=criterion,
                context=context,
            )

        prompt = build_llm_prompt(
            criterion=criterion,
            context=context,
        )
        schema = normalize_json_schema(criterion.expected_output_schema)

        try:
            response = _post_with_retry(
                endpoint=self.config.endpoint,
                api_key=self.config.api_key,
                model=self.config.model,
                prompt=prompt,
                schema=schema,
                timeout_seconds=self.config.timeout_seconds,
                retry_count=self.config.retry_count,
            )
        except requests.RequestException as exc:
            error_response: requests.Response | None = getattr(exc, "response", None)
            error_details = str(exc)

            if error_response is not None:
                error_details = f"{exc}; body={safe_json_body(error_response)}"

            return LLMProviderResult(
                status=LLMStepRunStatus.FAILED,
                payload={
                    "status": "failed",
                    "criteria_code": criterion.code,
                    "provider": self.provider_name,
                    "model": self.config.model,
                    "error": error_details,
                },
                summary="Gemini request failed.",
                derived_variables={},
                error_message=error_details,
            )

        try:
            parsed_payload = parse_gemini_response(response.json())
        except (ValueError, TypeError, KeyError) as exc:
            return LLMProviderResult(
                status=LLMStepRunStatus.FAILED,
                payload={
                    "status": "failed",
                    "criteria_code": criterion.code,
                    "provider": self.provider_name,
                    "model": self.config.model,
                    "error": f"Unexpected Gemini response shape: {exc}",
                    "raw_response": safe_json_body(response),
                },
                summary="Gemini returned an unexpected response shape.",
                derived_variables={},
                error_message=f"Unexpected Gemini response shape: {exc}",
            )

        summary = extract_result_summary(parsed_payload)
        structured_output = extract_structured_output(parsed_payload)
        score = extract_result_score(parsed_payload)

        return LLMProviderResult(
            status=LLMStepRunStatus.COMPLETED,
            payload={
                "status": "completed",
                "criteria_code": criterion.code,
                "provider": self.provider_name,
                "model": self.config.model,
                "output": parsed_payload,
            },
            score=score,
            summary=summary,
            structured_output=structured_output,
            derived_variables=extract_derived_variables(parsed_payload),
        )


def build_llm_prompt(
    criterion: LLMCriterion,
    context: dict[str, Any],
) -> str:
    customer_inputs = json.dumps(
        context.get("customer_inputs", {}),
        ensure_ascii=True,
        indent=2,
        sort_keys=True,
    )
    derived_variables = json.dumps(
        context.get("derived_variables", {}),
        ensure_ascii=True,
        indent=2,
        sort_keys=True,
    )
    page_previews = json.dumps(
        context.get("page_previews", []),
        ensure_ascii=True,
        indent=2,
    )
    missing_input_keys = json.dumps(
        context.get("missing_input_keys", []),
        ensure_ascii=True,
    )

    return (
        "You are evaluating a project's website content for a single LLM scoring criterion.\n"
        "Use only the provided context. Do not invent claims, URLs, or facts.\n"
        "If context is incomplete, reflect that in the result.\n\n"
        f"Criterion code: {criterion.code}\n"
        f"Criterion description: {criterion.description}\n\n"
        f"Customer inputs:\n{customer_inputs}\n\n"
        f"Derived variables:\n{derived_variables}\n\n"
        f"Missing declared input keys: {missing_input_keys}\n\n"
        f"Fetched page previews:\n{page_previews}\n"
    )


def normalize_json_schema(schema: Any) -> dict[str, Any]:
    if isinstance(schema, dict) and isinstance(schema.get("type"), str):
        return schema

    if isinstance(schema, dict):
        properties = {
            key: normalize_json_schema(value)
            for key, value in schema.items()
        }
        return {
            "type": "object",
            "properties": properties,
            "required": list(properties.keys()),
        }

    if isinstance(schema, list):
        if not schema:
            return {"type": "array", "items": {}}
        return {
            "type": "array",
            "items": normalize_json_schema(schema[0]),
        }

    if isinstance(schema, str):
        primitive_type = schema.lower()
        if primitive_type in {"string", "number", "integer", "boolean"}:
            return {"type": primitive_type}

    return {}


def parse_gemini_response(body: Any) -> dict[str, Any]:
    if isinstance(body, dict) and "output_text" in body and isinstance(body["output_text"], str):
        parsed = json.loads(body["output_text"])
        if not isinstance(parsed, dict):
            raise TypeError("output_text did not contain a JSON object")
        return parsed

    structured_output = _extract_structured_output_from_interaction(body)
    if structured_output is not None:
        return {
            "raw_response": body,
            "structured_output": structured_output,
        }

    if isinstance(body, dict) and "output" in body and isinstance(body["output"], dict):
        return body["output"]

    if isinstance(body, dict):
        return body

    raise TypeError("response body is not a JSON object")


def extract_result_summary(payload: dict[str, Any]) -> str | None:
    structured_output = payload.get("structured_output")
    if isinstance(structured_output, dict):
        structured_summary = structured_output.get("summary")
        if isinstance(structured_summary, str) and structured_summary.strip():
            return structured_summary.strip()

    summary = payload.get("summary")
    if isinstance(summary, str) and summary.strip():
        return summary.strip()
    return None


def extract_derived_variables(payload: dict[str, Any]) -> dict[str, Any]:
    structured_output = payload.get("structured_output")
    if isinstance(structured_output, dict):
        derived_variables = structured_output.get("derived_variables")
        if isinstance(derived_variables, dict):
            return derived_variables

    derived_variables = payload.get("derived_variables")
    if isinstance(derived_variables, dict):
        return derived_variables
    return {}


def extract_result_score(payload: dict[str, Any]) -> float | None:
    structured_output = extract_structured_output(payload)
    if structured_output is None:
        return None

    score = structured_output.get("score")
    if isinstance(score, (int, float)):
        return float(score)
    return None


def extract_structured_output(payload: dict[str, Any]) -> dict[str, Any] | None:
    structured_output = payload.get("structured_output")
    if isinstance(structured_output, dict):
        return structured_output
    return None


def safe_json_body(response: requests.Response) -> Any:
    try:
        return response.json()
    except ValueError:
        return response.text


def _read_non_empty_env(name: str) -> str | None:
    value = os.getenv(name)

    if value is None or not value.strip():
        return None

    return value.strip()


def _post_with_retry(
    endpoint: str,
    api_key: str,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    timeout_seconds: int,
    retry_count: int,
) -> requests.Response:
    response: requests.Response | None = None

    for attempt in range(retry_count + 1):
        response = requests.post(
            endpoint,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "input": prompt,
                "response_format": {
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": schema,
                },
            },
            timeout=timeout_seconds,
        )

        if response.status_code < 500:
            response.raise_for_status()
            return response

        if attempt < retry_count:
            time.sleep(1.0)

    assert response is not None
    response.raise_for_status()
    return response


def _extract_structured_output_from_interaction(body: Any) -> dict[str, Any] | None:
    if not isinstance(body, dict):
        return None

    steps = body.get("steps")
    if not isinstance(steps, list):
        return None

    for step in steps:
        if not isinstance(step, dict):
            continue

        if step.get("type") != "model_output":
            continue

        content = step.get("content")
        if not isinstance(content, list):
            continue

        for item in content:
            if not isinstance(item, dict):
                continue

            text = item.get("text")
            if not isinstance(text, str):
                continue

            try:
                parsed_text = json.loads(text)
            except json.JSONDecodeError:
                continue

            if isinstance(parsed_text, dict):
                return parsed_text

    return None
