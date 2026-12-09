# RSRoute
# Copyright (c) 2026 ItzRustam
# SPDX-License-Identifier: BSD-3-Clause

"""Helpful tools for server to improve code reusability"""

from pydantic import BaseModel
from typing import Optional, Any, Dict, List, Tuple, Type
from fastapi import status
from fastapi.responses import JSONResponse
from langchain.messages import AIMessage
from dotenv import load_dotenv
import os
from app.auth import auth
from app.Errors import AuthenticationError, InvalidMasterKey, InvalidRequest

# NOTE: Do not use it directly, always make .copy() and then edit/send.
PARAMS_INFO : Dict[str, str] = {
    "query": "Input to Model",
    "master_key": "rsroute key, mandatory to send response, change it in `.env`",
    "model": "Model name",
    "temperature": "Model creativity scale from 0.0 to 1.0 default is 0.7. Mid-Creative",
    "max_tokens": "Maximum Tokens To generate in each request",
    "max_retries": "Maximum automated retry attempts on request failure (default: 2)",
    "top_p": "Nucleus sampling token selection boundary (0.0 to 1.0)",
    "end_point": "Custom url to connect to model.",
    "tools_info" : "Bind Your Tool. (only in `/agent` mode)",

    "tools_info_example (not a parameter)": """[{"name": "tool_name", "description": "tool_description"}, {"name": "tool2_name", "description": "description of tool2"}]"""
}

class ResponseTemplate(BaseModel):
    """FastAPI server response Template."""
    status_code : int = status.HTTP_200_OK
    content : Any
    query : Any
    error : str
    login : bool
    auth: bool
    # Optional when .invoke() never trigers
    usage_metadata : Optional[dict] = None
    response_metadata : Optional[dict] = None

    # Optional when model never initlized.
    initlized_parameters : Optional[dict] = None

ChatTemplate = ResponseTemplate

class AgentTemplate(BaseModel):
    """FastAPI server response Template For Agent."""
    status_code : int = status.HTTP_200_OK
    content : Any
    tool_calls : Optional[List[Dict[Any, Any]]] = []
    query : Any
    error : str
    login : bool
    auth: bool
    # Optional when .invoke() never trigers
    usage_metadata : Optional[dict] = None
    response_metadata : Optional[dict] = None

    # Optional when model never initlized.
    initlized_parameters : Optional[dict] = None


def send_error_response(
    template_cls: Type[BaseModel],
    status_code: int,
    content: str,
    error: str,
    login: bool,
    query: Any,
    auth_enabled: bool,
) -> JSONResponse:
    """Build an error template and return a JSONResponse with matching HTTP status code."""
    payload = template_cls(
        status_code=status_code,
        content=content,
        error=error,
        login=login,
        query=query,
        auth=auth_enabled,
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump())


def authenticate_request(
    auth_enabled: bool,
    master_key: str,
    query: Any,
    template_cls: Type[BaseModel],
) -> Tuple[bool, Optional[JSONResponse]]:
    """Authenticate a request when auth is enabled, returning (login, error_response)."""
    if not auth_enabled:
        return False, None

    try:
        login = auth(master_key=master_key)
        return login, None
    except (AuthenticationError, InvalidMasterKey) as exc:
        return False, send_error_response(
            template_cls=template_cls,
            status_code=status.HTTP_401_UNAUTHORIZED,
            content="Authentication Failed",
            error=str(exc),
            login=False,
            query=query,
            auth_enabled=auth_enabled,
        )
    except Exception as exc:
        return False, send_error_response(
            template_cls=template_cls,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content="Authentication Failed",
            error=str(exc),
            login=False,
            query=query,
            auth_enabled=auth_enabled,
        )


def classify_runtime_error(exc: Exception) -> int:
    """Map runtime exceptions from model(query) to appropriate HTTP status codes."""
    if isinstance(exc, InvalidRequest):
        return status.HTTP_400_BAD_REQUEST

    upstream_code = getattr(exc, "status_code", None)
    cls_name = exc.__class__.__name__.lower()
    msg = str(exc).lower()

    if "timeout" in cls_name or "timeout" in msg or "timed out" in msg or upstream_code in (408, 504):
        return status.HTTP_504_GATEWAY_TIMEOUT
    if "ratelimit" in cls_name or "rate limit" in msg or "429" in msg or "quota" in msg or "resource_exhausted" in msg or upstream_code == 429:
        return status.HTTP_429_TOO_MANY_REQUESTS
    if "badrequest" in cls_name or "invalidargument" in cls_name or upstream_code in (400, 422):
        return status.HTTP_400_BAD_REQUEST
    return status.HTTP_502_BAD_GATEWAY


def convertAgentResponse(response : AIMessage, 
    query : Any, 
    error : str, 
    auth : bool, 
    login : bool, 
    initlized_params : dict,
    status_code : int = status.HTTP_200_OK,
) -> JSONResponse:
    """RSRoute tool to convert Model AIMessage to FastAPI result according to AgentTemplate"""
    # Metadata & content
    content = response.content
    usage_metadata : dict = response.usage_metadata
    response_metadata : dict = response.response_metadata

    tool_calls = response.tool_calls

    # Pydantic Instance
    result = AgentTemplate(status_code=status_code,
                              content=content,
                              tool_calls=tool_calls,
                              query=query,
                              error=error,
                              login=login,
                              auth=auth,
                              usage_metadata=usage_metadata,
                              response_metadata=response_metadata,
                              initlized_parameters=initlized_params)

    # returning JSONResponse
    return JSONResponse(status_code=status_code, content=result.model_dump())


def convertResponse(response : AIMessage, 
    query : Any, 
    error : str, 
    auth : bool, 
    login : bool, 
    initlized_params : dict,
    status_code : int = status.HTTP_200_OK,
) -> JSONResponse:
    """RSRoute tool to convert Model AIMessage to FastAPI result according to ResponseTemplate"""
    # Metadata & content
    content = response.content
    usage_metadata : dict = response.usage_metadata
    response_metadata : dict = response.response_metadata

    # Pydantic Instance
    result = ResponseTemplate(status_code=status_code,
                              content=content,
                              query=query,
                              error=error,
                              login=login,
                              auth=auth,
                              usage_metadata=usage_metadata,
                              response_metadata=response_metadata,
                              initlized_parameters=initlized_params)

    # returning JSONResponse
    return JSONResponse(status_code=status_code, content=result.model_dump())

def get_org_id():
    """automatically pick OpenAI Org Id from .env"""
    load_dotenv()

    candidates = [
        "org_id", "ORG_ID",
        "organization_id", "ORGANIZATION_ID",
        "openai_org_id", "OPENAI_ORG_ID"
    ]

    for candidate in candidates:
        val = os.getenv(candidate)

        if val:
            return val

    return None