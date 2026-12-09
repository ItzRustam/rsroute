# RSRoute
# Copyright (c) 2026 ItzRustam
# SPDX-License-Identifier: BSD-3-Clause

"""Purpose: separate Groq Route from other routes."""

from app.providers import ChatGroq, GroqAgent
from fastapi import APIRouter, Body, status
from app.Errors import *
from dotenv import load_dotenv
import os
from app.auth import auth_exits
from app.server.tools import (
    ResponseTemplate,
    convertResponse,
    AgentTemplate,
    convertAgentResponse,
    PARAMS_INFO,
    authenticate_request,
    send_error_response,
    classify_runtime_error,
)
from app.defaults import DEFAULT_GROQ_MODEL, MAX_TOKENS, TEMPERATURE, MAX_RETRIES, QUERY
from typing import Any, Dict, List, Optional

load_dotenv()  # Loading Environment

# AUTH ENABLE or DISABLE
AUTH_ENABLE = auth_exits()  # True, False

router = APIRouter(
    prefix="/v1/groq",
    tags=["Groq", "ChatModel", "Agent"]
)


@router.get("/parameters")
@router.get("/parameter")
def parameters() -> dict:
    """Return supported parameter information for Groq."""
    params = PARAMS_INFO.copy()

    # Remove parameters that Groq does not support
    params.pop("top_p", None)

    # Change/ensure max_tokens is formatted according to Groq
    if "max_token" in params:
        params["max_tokens"] = params.pop("max_token")

    # Update model parameter description for Groq default
    params["model"] = f"Model name, default is {DEFAULT_GROQ_MODEL}"

    return params


@router.post("/chat")
def chat(
    query: Any = Body(QUERY),
    master_key: str = Body(""),
    model: str = Body(DEFAULT_GROQ_MODEL),
    temperature: float = Body(TEMPERATURE),
    max_tokens: int = Body(MAX_TOKENS),
    max_retries: int = Body(MAX_RETRIES),
    end_point: Optional[str] = Body(None),
):
    """Chat endpoint for Groq models."""
    if not isinstance(query, list):
        query = [query]

    ERROR = "No Error Found"
    LOGIN, auth_error = authenticate_request(
        auth_enabled=AUTH_ENABLE,
        master_key=master_key,
        query=query,
        template_cls=ResponseTemplate,
    )
    if auth_error is not None:
        return auth_error

    if not os.getenv("GROQ_API_KEY"):
        return send_error_response(
            template_cls=ResponseTemplate,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content="Invalid Request",
            error="No Groq API Key Found, try to edit `.env`",
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        model_instance: ChatGroq = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            max_retries=max_retries,
            end_point=end_point,
        )
    except Exception as E:
        return send_error_response(
            template_cls=ResponseTemplate,
            status_code=status.HTTP_400_BAD_REQUEST,
            content="Invalid Request",
            error=str(E),
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        result = model_instance(query)  # getting result
    except Exception as E:
        return send_error_response(
            template_cls=ResponseTemplate,
            status_code=classify_runtime_error(E),
            content="Request Error",
            error=str(E),
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )
    else:
        # output for request
        return convertResponse(
            response=result,
            query=query,
            error=ERROR,
            auth=AUTH_ENABLE,
            login=LOGIN,
            initlized_params=model_instance.get_params()
        )


@router.post("/agent")
def agent(
    query: Any = Body(QUERY),
    master_key: str = Body(""),
    model: str = Body(DEFAULT_GROQ_MODEL),
    temperature: float = Body(TEMPERATURE),
    max_tokens: int = Body(MAX_TOKENS),
    max_retries: int = Body(MAX_RETRIES),
    end_point: Optional[str] = Body(None),
    tools_info: List[Dict[str, str]] = Body(None)
):
    """Agent endpoint for Groq models with tool binding."""
    if not isinstance(query, list):
        query = [query]

    ERROR = "No Error Found"
    LOGIN, auth_error = authenticate_request(
        auth_enabled=AUTH_ENABLE,
        master_key=master_key,
        query=query,
        template_cls=AgentTemplate,
    )
    if auth_error is not None:
        return auth_error

    if not os.getenv("GROQ_API_KEY"):
        return send_error_response(
            template_cls=AgentTemplate,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content="Invalid Request",
            error="No Groq API Key Found, try to edit `.env`",
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        model_instance: GroqAgent = GroqAgent(
            api_key=os.getenv("GROQ_API_KEY"),
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            max_retries=max_retries,
            end_point=end_point,
            tools_info=tools_info
        )
    except Exception as E:
        return send_error_response(
            template_cls=AgentTemplate,
            status_code=status.HTTP_400_BAD_REQUEST,
            content="Invalid Request",
            error=str(E),
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        result = model_instance(query)  # getting result
    except Exception as E:
        return send_error_response(
            template_cls=AgentTemplate,
            status_code=classify_runtime_error(E),
            content="Request Error",
            error=str(E),
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )
    else:
        # output for request
        return convertAgentResponse(
            response=result,
            query=query,
            error=ERROR,
            auth=AUTH_ENABLE,
            login=LOGIN,
            initlized_params=model_instance.get_params()
        )

