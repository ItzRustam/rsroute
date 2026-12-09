# RSRoute
# Copyright (c) 2026 ItzRustam
# SPDX-License-Identifier: BSD-3-Clause

"BaseErrors for RSRoute"

class RSRouteError(Exception):
    """Base exception for all RSRoute exceptions."""

    status_code = 500


class AuthenticationError(RSRouteError):
    """Raised when authentication fails."""

    status_code = 401


class InvalidMasterKey(RSRouteError):
    """Raised when the master key format is invalid."""

    status_code = 401


class InvalidAPIkey(RSRouteError):
    """Raised when the API key is Invalid or Not Given"""

    status_code = 503


class UnsupportedProvider(RSRouteError):
    """Raised when an unsupported provider is requested."""

    status_code = 400


class ProviderNotConfigured(RSRouteError):
    """Raised when a provider is not configured."""

    status_code = 500


class InvalidRequest(RSRouteError):
    """Raised when a request is invalid."""

    status_code = 400


class ProviderConnectionError(RSRouteError):
    """Raised when a provider cannot be reached."""

    status_code = 502


class GenerationError(RSRouteError):
    """Raised when text generation fails."""

    status_code = 502


if __name__ == "__main__":
    raise UnsupportedProvider("Groq Not Supported")