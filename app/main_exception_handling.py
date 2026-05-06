# app/main_exception_handling.py
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

app = FastAPI()

class CustomExceptionA(Exception):
    def __init__(self, message: str = "Custom Error A occurred", details: Optional[str] = None):
        self.message = message
        self.details = details
        self.status_code = status.HTTP_400_BAD_REQUEST
        super().__init__(self.message)

class CustomExceptionB(Exception):
    def __init__(self, message: str = "Resource not found", resource_id: Optional[int] = None):
        self.message = message
        self.resource_id = resource_id
        self.status_code = status.HTTP_404_NOT_FOUND
        super().__init__(self.message)

class ErrorResponse(BaseModel):
    error_code: int
    error_type: str
    message: str
    details: Optional[str] = None
    timestamp: str

@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error_code=exc.status_code,
            error_type="CustomExceptionA",
            message=exc.message,
            details=exc.details,
            timestamp=datetime.now().isoformat()
        ).dict()
    )

@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error_code=exc.status_code,
            error_type="CustomExceptionB",
            message=exc.message,
            details=f"Resource ID: {exc.resource_id}" if exc.resource_id else None,
            timestamp=datetime.now().isoformat()
        ).dict()
    )

fake_db = {
    1: {"name": "Item 1", "value": 100},
    2: {"name": "Item 2", "value": 200},
}

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    if item_id not in fake_db:
        raise CustomExceptionB(message="Item not found in database", resource_id=item_id)
    return {"item_id": item_id, **fake_db[item_id]}

@app.post("/validate/{param}")
async def validate_param(param: str):
    if not param or len(param) < 3:
        raise CustomExceptionA(
            message="Invalid parameter length", 
            details=f"Parameter '{param}' must be at least 3 characters long"
        )
    if param.isdigit():
        raise CustomExceptionA(
            message="Parameter cannot be numeric only",
            details="Please provide a non-numeric parameter"
        )
    return {"status": "success", "param": param, "length": len(param)}

@app.get("/trigger-error/{error_type}")
async def trigger_error(error_type: str):
    if error_type == "A":
        raise CustomExceptionA("Forced error type A")
    elif error_type == "B":
        raise CustomExceptionB("Forced error type B", resource_id=999)
    else:
        return {"message": f"No error triggered for type {error_type}"}