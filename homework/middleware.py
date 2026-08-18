from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse

from auth import decode_token


class AuthorizationMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        method = request.method
        path = request.url.path

        # CORS preflight
        if method == "OPTIONS":
            return await call_next(request)

        # Các route cần Admin
        is_admin_route = False

        if method == "POST" and path == "/admin/exams":
            is_admin_route = True

        elif method == "GET" and path == "/admin/results":
            is_admin_route = True

        elif method == "PATCH" and path.startswith("/admin/exams/"):
            if path.endswith("/lock"):
                is_admin_route = True

        elif method == "DELETE" and path.startswith("/admin/exams/"):
            is_admin_route = True

        # Không phải route Admin
        if not is_admin_route:
            return await call_next(request)

        # Lấy Authorization header
        authorization = request.headers.get("Authorization")

        if not authorization:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Thiếu token"
                }
            )

        try:
            scheme, token = authorization.split(" ")

            if scheme.lower() != "bearer":
                raise Exception()

            payload = decode_token(token)

        except Exception:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Token không hợp lệ"
                }
            )

        # Kiểm tra role
        if payload.get("role") != "admin":
            return JSONResponse(
                status_code=403,
                content={
                    "detail": "Chỉ Admin mới có quyền"
                }
            )

        return await call_next(request)