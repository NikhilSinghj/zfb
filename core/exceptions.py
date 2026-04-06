from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework.exceptions import ValidationError, AuthenticationFailed, NotAuthenticated
from rest_framework.response import Response
from rest_framework.views import exception_handler

from rest_framework_simplejwt.exceptions import InvalidToken, TokenError


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if isinstance(exc, Http404):
        return _error_response(404, "The requested resource was not found.")

    if isinstance(exc, PermissionDenied):
        return _error_response(403, "You do not have permission to perform this action.")

    if response is None:
        return response

    if isinstance(exc, ValidationError):
        return Response({
            "status_code": response.status_code,
            "detail": "Validation failed.",
            "errors": _flatten_errors(response.data),
        }, status=response.status_code)


    if isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
        return _error_response(response.status_code, "Authentication credential were not provided.")
    
    if isinstance(exc, (InvalidToken, TokenError)):
        return _error_response(response.status_code, "Token is invalid or expired.")


    return _error_response(
        response.status_code,
        _extract_detail(response.data, exc)
    )


def _error_response(status_code, message):
    return Response({
        "status_code": status_code,
        "detail": message,
        "errors": None,
    }, status=status_code)


def _extract_detail(data, exc):
    if isinstance(data, dict):
        return data.get("detail", str(exc))
    return str(data)


def _flatten_errors(data, prefix=""):
    errors = {}

    if isinstance(data, dict):
        for key, value in data.items():
            new_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                errors.update(_flatten_errors(value, new_key))
            else:
                errors[new_key] = [str(v) for v in value] if isinstance(value, list) else str(value)

    elif isinstance(data, list):
        errors[prefix or "non_field_errors"] = [str(v) for v in data]

    return errors