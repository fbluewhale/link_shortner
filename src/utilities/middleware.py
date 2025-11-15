from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import uuid

class CorrelationIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        correlation_id = str(uuid.uuid4())
        # Add the correlation ID to the request's state to be accessible in endpoint handlers
        request.state.correlation_id = correlation_id
        response = await call_next(request)
        # Add the correlation ID to the response headers
        response.headers['X-Correlation-ID'] = correlation_id
        return response