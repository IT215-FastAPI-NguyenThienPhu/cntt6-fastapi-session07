# PHẦN 1: CHỈ RA LỖI BẰNG TEST CASE
# Test case 1:
# - Dữ liệu gửi lên: order_id = 999
# - Kết quả hiện tại: Mã HTTP 200 OK, Body trả về {"message": "Order not found"}
# - Kết quả đúng mong muốn: Mã HTTP 404 Not Found, kèm cấu trúc báo lỗi chuẩn của APIResponse.
# - Lỗi phát hiện: Dùng lệnh "return" bình thường thay vì dùng "raise HTTPException(status_code=404...)" nên API vẫn hiểu là gọi thành công và trả về mã ảo 200.
# Test case 2:
# - Dữ liệu gửi lên: order_id = 1
# - Kết quả hiện tại: Mã HTTP 200 OK, Body lộ toàn bộ dữ liệu nội bộ bao gồm profit_margin và supplier_id.
# - Kết quả đúng mong muốn: Mã HTTP 200 OK, Body chỉ chứa id, customer_name, và total_amount.
# - Lỗi phát hiện: Trả thẳng dictionary lấy từ Database ra cho người dùng mà không tạo một class Schema (Response DTO) để lọc đi các trường nhạy cảm.

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime
from typing import Any, Optional
app = FastAPI()

class APIResponse(BaseModel):
    success: bool
    statusCode: int
    message: str
    data: Optional[Any] = None
    errors: Optional[Any] = None
    timestamp: str
    path: str

def success_response(data: Any, message: str, request: Request) -> APIResponse:
    return APIResponse(
        success=True,
        statusCode=200,
        message=message,
        data=data,
        timestamp=datetime.utcnow().isoformat() + "Z",
        path=request.url.path
    )
@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=APIResponse(
            success=False, statusCode=exc.status_code, message=exc.detail,
            timestamp=datetime.utcnow().isoformat() + "Z", path=request.url.path
        ).dict()
    )

orders_db = [
    {
        "id": 1,
        "customer_name": "Nguyen Van A",
        "total_amount": 1500000.0,
        "profit_margin": 0.25,
        "supplier_id": "SUP_DELL_01"
    },
    {
        "id": 2,
        "customer_name": "Tran Thi B",
        "total_amount": 350000.0,
        "profit_margin": 0.30,
        "supplier_id": "SUP_LOGI_02"
    }
]

class OrderResponseDTO(BaseModel):
    id: int
    customer_name: str
    total_amount: float
@app.get("/orders/{order_id}", response_model=APIResponse)
def get_order_detail(order_id: int, request: Request):
    for order in orders_db:
        if order.get("id") == order_id:
            order_dto = OrderResponseDTO(**order)
            return success_response(order_dto, "Lay thong tin don hang thanh cong", request)
    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )