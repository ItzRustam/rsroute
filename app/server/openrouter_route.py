# RSRoute
# Copyright (c) 2026 ItzRustam
# SPDX-License-Identifier: BSD-3-Clause

"""Purpose: separate OpenRouter Route from other routes."""

from app.providers import ChatOpenRouter, OpenRouterAgent
from app.defaults import DEFAULT_OPENROUTER_MODEL, MAX_TOKENS, TEMPERATURE, MAX_RETRIES, QUERY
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
from typing import Dict, Any, List, Optional

load_dotenv()  # Loading Environment

# AUTH ENABLE or DISABLE
AUTH_ENABLE = auth_exits()  # True, False

router = APIRouter(
    prefix="/v1/openrouter",
    tags=["OpenRouter", "Agent", "ChatModel"]
)


@router.get("/parameters")
@router.get("/parameter")
def parameters() -> dict:
    """Return supported parameter information for OpenRouter."""
    params = PARAMS_INFO.copy()
    params.pop("top_p", None)
    params["model"] = f"Model name, default is {DEFAULT_OPENROUTER_MODEL}"
    params["max_tokens"] = f"Maximum tokens to generate in each request, default is {MAX_TOKENS}"
    params["temperature"] = f"Sampling temperature from 0.0 to 2.0, default is {TEMPERATURE}"
    params["app_title"] = "Application title for OpenRouter rankings (default: 'RSRoute')"
    params["app_url"] = "Application URL for OpenRouter rankings (default: 'https://www.rsroute.freedev.app/')"
    params["app_categories"] = "List of category strings for OpenRouter rankings"
    params["providers"] = "OpenRouter provider preferences dictionary (e.g. {'order': ['OpenAI']})"
    return params


@router.post("/chat")
def chat(
    query: Any = Body(QUERY),
    master_key: str = Body(""),
    model: str = Body(DEFAULT_OPENROUTER_MODEL),
    temperature: float = Body(TEMPERATURE),
    max_tokens: int = Body(MAX_TOKENS),
    app_title: str = Body("RSRoute"),
    app_url: str = Body("https://www.rsroute.freedev.app/"),
    app_categories: Optional[List[str]] = Body(None),
    max_retries: int = Body(MAX_RETRIES),
    providers: Optional[Dict[Any, Any]] = Body(None),
    end_point: Optional[str] = Body(None),
):
    """Chat endpoint for OpenRouter models."""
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

    if not os.getenv("OPENROUTER_API_KEY"):
        return send_error_response(
            template_cls=ResponseTemplate,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content="Invalid Request",
            error="No OpenRouter API Key Found, try to edit `.env`",
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        model_instance: ChatOpenRouter = ChatOpenRouter(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            app_title=app_title,
            app_url=app_url,
            app_categories=app_categories,
            max_retries=max_retries,
            providers=providers,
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
    model: str = Body(DEFAULT_OPENROUTER_MODEL),
    temperature: float = Body(TEMPERATURE),
    max_tokens: int = Body(MAX_TOKENS),
    app_title: str = Body("RSRoute"),
    app_url: str = Body("https://www.rsroute.freedev.app/"),
    app_categories: Optional[List[str]] = Body(None),
    max_retries: int = Body(MAX_RETRIES),
    providers: Optional[Dict[Any, Any]] = Body(None),
    end_point: Optional[str] = Body(None),
    tools_info: Optional[List[Dict[str, str]]] = Body(None),
):
    """Agent endpoint for OpenRouter models with tool binding."""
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

    if not os.getenv("OPENROUTER_API_KEY"):
        return send_error_response(
            template_cls=AgentTemplate,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content="Invalid Request",
            error="No OpenRouter API Key Found, try to edit `.env`",
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        model_instance: OpenRouterAgent = OpenRouterAgent(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            app_title=app_title,
            app_url=app_url,
            app_categories=app_categories,
            max_retries=max_retries,
            providers=providers,
            end_point=end_point,
            tools_info=tools_info,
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

