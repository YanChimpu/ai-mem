"""
Auth router — WeChat Mini Program login.

POST /api/auth/login — exchange wx.login() code for session token.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
async def wechat_login():
    """
    Exchange WeChat login code for a session token.

    Request:
        { "code": "wx_login_code" }

    Response:
        { "token": "...", "openid": "...", "is_new_user": bool }
    """
    raise NotImplementedError
