from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, EmailStr, conint, constr
from typing import Optional

app = FastAPI(title="Task 10.2 — Validation Error Handling")


# ---------- Request model ----------

class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"


# ---------- Response models ----------

class UserOut(BaseModel):
    username: str
    age: int
    email: str
    phone: str


class ValidationErrorDetail(BaseModel):
    field: str
    message: str


class ValidationErrorResponse(BaseModel):
    status_code: int
    error: str
    details: list[ValidationErrorDetail]


# ---------- Custom validation error handler ----------

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    print(f"[VALIDATION ERROR] {exc.errors()}")
    details = [
        ValidationErrorDetail(
            field=" -> ".join(str(loc) for loc in err["loc"]),
            message=err["msg"],
        )
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=ValidationErrorResponse(
            status_code=422,
            error="ValidationError",
            details=details,
        ).model_dump(),
    )


# ---------- Endpoint ----------

@app.post("/users", response_model=UserOut, status_code=201)
def register_user(user: User):
    return UserOut(
        username=user.username,
        age=user.age,
        email=user.email,
        phone=user.phone or "Unknown",
    )
