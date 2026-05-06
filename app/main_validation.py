# app/main_validation.py
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, conint, constr, EmailStr
from typing import Optional
from datetime import datetime

app = FastAPI()

class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    age: conint(gt=18, lt=150)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = Field('Unknown')
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "age": 25,
                "email": "john@example.com",
                "password": "securepass123",
                "phone": "+1234567890"
            }
        }

class ValidationErrorResponse(BaseModel):
    error_code: int
    error_type: str
    message: str
    validation_errors: list
    timestamp: str

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        error_detail = {
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "error_type": error["type"]
        }
        errors.append(error_detail)
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ValidationErrorResponse(
            error_code=422,
            error_type="ValidationError",
            message="Request validation failed",
            validation_errors=errors,
            timestamp=datetime.now().isoformat()
        ).dict()
    )

@app.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(user: User):
    return {
        "status": "success",
        "message": f"User {user.username} registered successfully",
        "user_data": {
            "username": user.username,
            "age": user.age,
            "email": user.email,
            "phone": user.phone
        }
    }

@app.put("/users/{user_id}")
async def update_user(user_id: int, user: User):
    if user_id <= 0:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    return {
        "status": "success",
        "message": f"User {user_id} updated successfully",
        "updated_data": user.dict(exclude={'password'})
    }

@app.post("/validate-test")
async def test_validation(user: User):
    return {
        "valid": True,
        "message": "All validations passed",
        "user": user.dict(exclude={'password'})
    }