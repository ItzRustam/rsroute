# RSRoute
# Copyright (c) 2026 ItzRustam
# SPDX-License-Identifier: BSD-3-Clause

"""Purpose: saprate Gemini Route from Other's route."""
"""TODO: /embed end point for embedding models"""

from app.providers import ChatGemini, GeminiAgent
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

from app.defaults import DEFAULT_GEMINI_MODEL, MAX_RETRIES, MAX_TOKENS, TEMPERATURE, QUERY

from typing import Dict, Any, List, Optional

load_dotenv() # Loading Environment

# AUTH ENABLE or DISABLE
AUTH_ENABLE = auth_exits() # True, False




router = APIRouter(
    prefix="/v1/gemini",
    tags=["Gemini", "Google", "Agent", "ChatModel"]
)

@router.get("/parameters")
@router.get("/parameter")
def parameters() -> dict:
    params = PARAMS_INFO.copy()
    params["thinking_budget"] = " configure the token limits for reasoning and chain-of-thought processing in supported Google Gemini models"
    params["thinking_level"] = " parameter allows you to control the depth of reasoning tokens that Gemini 3+ models generate before producing a final answer."
    return params

@router.post("/chat")
def chat(
        query : Any = Body(QUERY),
        master_key : str = Body(""),
        model : str = Body(DEFAULT_GEMINI_MODEL),
        temperature : float = Body(TEMPERATURE),
        max_tokens : int = Body(MAX_TOKENS),
        top_p : float = Body(1.0),
        max_retries: float = Body(MAX_RETRIES),
        # Base url
        end_point : str = Body(None),
        thinking_level : str = Body(None),
        thinking_budget : int = Body(None)
        ):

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

    if not os.getenv("GOOGLE_API_KEY"):
        return send_error_response(
            template_cls=ResponseTemplate,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content="Invalid Request",
            error="No Google API Key Found, try to edit `.env`",
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        model_instance: ChatGemini = ChatGemini(
            api_key=os.getenv("GOOGLE_API_KEY"),
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            max_retries=max_retries,
            top_p=top_p,
            end_point=end_point,
            thinking_budget=thinking_budget,
            thinking_level=thinking_level,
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
            initlized_params=model_instance.get_params(),
        )



@router.post("/agent")
def agent(
    query: Any = Body(QUERY),
    master_key: str = Body(""), 
    model: str = Body(DEFAULT_GEMINI_MODEL), 
    temperature: float = Body(TEMPERATURE),
    max_tokens: int = Body(MAX_TOKENS),
    max_retries : int = Body(MAX_RETRIES),
    top_p: float = Body(1.0),
    end_point: str = Body(None),
    thinking_level: str = Body(None),
    thinking_budget: int = Body(None),
    tools_info: List[Dict[str, str]] = Body(None) # Forces it to read from JSON body
):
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

    if not os.getenv("GOOGLE_API_KEY"):
        return send_error_response(
            template_cls=AgentTemplate,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content="Invalid Request",
            error="No Google API Key Found, try to edit `.env`",
            login=LOGIN,
            query=query,
            auth_enabled=AUTH_ENABLE,
        )

    try:
        model_instance: GeminiAgent = GeminiAgent(
            api_key=os.getenv("GOOGLE_API_KEY"),
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            max_retries=max_retries,
            top_p=top_p,
            end_point=end_point,
            thinking_budget=thinking_budget,
            thinking_level=thinking_level,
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
            initlized_params=model_instance.get_params(),
        )



