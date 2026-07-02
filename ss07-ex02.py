# PHẦN 1: CHỈ RA LỖI BẰNG TEST CASE
# 
# Test case 1:
# - Dữ liệu/Endpoint gửi lên: PUT /orders/999/status với status="SHIPPING"
# - Kết quả hiện tại: Mã HTTP 200 OK, Body: {"statusCode": 200, "message": "Cập nhật thành công", "data": null}
# - Kết quả đúng mong muốn: Mã HTTP 404 Not Found, kèm thông báo lỗi "Order not found".
# - Lỗi phát hiện: Dùng hàm print() thay vì raise HTTPException khi không tìm thấy order. Luồng code không bị chặn lại (lọt luồng) mà tiếp tục chạy xuống dưới cùng và trả về mã ảo 200.
# 
# Test case 2:
# - Dữ liệu/Endpoint gửi lên: PUT /orders/1/status với status="TRONG_SANG"
# - Kết quả hiện tại: Mã HTTP 200 OK, Body: {"error": "Trạng thái không hợp lệ"}
# - Kết quả đúng mong muốn: Mã HTTP 400 Bad Request, kèm thông báo trạng thái không hợp lệ.
# - Lỗi phát hiện: Dùng lệnh return bình thường (chứa dict error) thay vì raise HTTPException(status_code=400). Điều này làm API vẫn báo thành công (mã 200) dù bản chất là lỗi validation. Vi phạm nguyên tắc "Sai thì raise".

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
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]
class StatusUpdate(BaseModel):
    status: str
valid_stastus = ["PENDING", "SHIPPING", "DELIVERED"]
@app.get("/orders/{order_id}")
def get_order(order_id: int):
    for order in orders_db:
        if order.get("id") == order_id:
            return order
    raise HTTPException(status_code=404, detail="Order not found")
@app.put("/orders/{order_id}/status", response_model=APIResponse)
def update_order_status(order_id: int, data: StatusUpdate, request: Request):
    if data.status not in valid_stastus:
        raise HTTPException(
            status_code=400,
            detail="Trạng thái không hợp lệ"
        )
        
    target_order = None
    for order in orders_db:
        if order.get("id") == order_id:
            target_order = order
            break
            
    if not target_order:
        raise HTTPException(
            status_code=404, 
            detail="Order not found"
        )
        
    target_order["status"] = data.status
    
    return success_response(target_order, "Cập nhật thành công", request)