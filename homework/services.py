from fastapi import HTTPException


def check_result_owner(current_user, username):
    if current_user["role"] == "admin":
        return True

    if current_user["username"] != username:
        raise HTTPException(
            status_code=403,
            detail="Bạn chỉ được xem kết quả của chính mình"
        )

    return True