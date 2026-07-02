from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime, timezone

app = FastAPI(
    title = "Manager Students"
)
# Tạo cấu trúc dữ liệu cho dữ liệu trả về
class APIResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any]
    error: Optional[Any]
    timestamp: str
    path: str

# Dữ liệu trả về thành công
def success_response(statusCode: int, message: str, data: Any, request: Request):
    return APIResponse(
        statusCode = statusCode,
        message = message,
        data = data,
        error = None,
        timestamp = datetime.now(timezone.utc).isoformat(),
        path = request.url.path
    )
# Dữ liệu trả về thất bại


# Định nghĩa dữ liệu client gửi lên.
class StudentRequestDTO(BaseModel):
    username: str
    email: str
    password: str

# Định nghĩa dữ liệu trả về cho client.
class StudentResponseDTO(BaseModel):
    username: str
    email: str

student_dtb = [
    {"id": 1, "username": "giahien", "email":"giahien@gmail.com", "password": "123"},
    {"id": 2, "username": "giakhanh", "email":"giakhanh@gmail.com", "password": "456"},
    {"id": 3, "username": "tuyetnhung", "email":"tuyetnhung@gmail.com", "password": "789"},
]

# Tạo API thêm sinh viên
@app.post("/students", tags=["Students"], status_code=status.HTTP_201_CREATED)
def create_students(student: StudentRequestDTO, request: Request):
    student_id = len(student_dtb) + 1
    new_student = {
        "id": student_id,
        "username": student.username, 
        "email": student.email, 
        "password": student.password
    }
    student_dtb.append(new_student)
    # return {
    #         "status_code": 201,
    #         "message": "Thêm thông tin thành công",
    #         "data": new_student
    #     }
    return success_response(201, "Thêm thành công", new_student, request)


# Tạo API để lấy sinh viên theo ID
@app.get("/students/{student_id}", tags=["Students"], response_model=APIResponse)
def get_student(student_id: int, request: Request):
    for s in student_dtb:
        if s.get("id") == student_id:
            # return {
            #     "status_code": 200,
            #     "message": "Lấy thông tin thành công",
            #     "data": s
            # }
            # return s 
            student_dto = StudentResponseDTO(**s)
            return success_response(201, "Thêm thành công", student_dto, request)
        
    raise HTTPException (
        status_code= 404,
        detail= "Không tìm thấy id"
    )
    
    
# Yêu cầu: Đọc đoạn code phía dưới và hiểu, phân tích
from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime
from typing import Any, Optional

# Khởi tạo ứng dụng FastAPI
app = FastAPI()

# --- 1. ĐỊNH NGHĨA SCHEMA (CÁI KHUÔN CHUNG) ---
# Dùng Pydantic để đảm bảo mọi phản hồi đều tuân theo đúng một định dạng
class APIResponse(BaseModel):
    success: bool
    statusCode: int
    message: str
    data: Optional[Any] = None
    errors: Optional[Any] = None
    timestamp: str
    path: str

# --- 2. HÀM HELPER CHO PHẢN HỒI THÀNH CÔNG ---
# Dùng để đóng gói dữ liệu thành công một cách nhanh gọn
def success_response(data: Any, message: str, request: Request) -> APIResponse:
    return APIResponse(
        success=True,
        statusCode=200,
        message=message,
        data=data,
        timestamp=datetime.utcnow().isoformat() + "Z",
        path=request.url.path
    )

# --- 3. GLOBAL EXCEPTION HANDLERS (TRẠM KIỂM SOÁT LỖI) ---

# Handler cho lỗi Validation (Dữ liệu gửi lên sai định dạng)
@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Trả về lỗi 422 với chi tiết lỗi từ Pydantic
    return JSONResponse(
        status_code=422,
        content=APIResponse(
            success=False, statusCode=422, message="Du lieu khong hop le",
            errors=exc.errors(), timestamp=datetime.utcnow().isoformat() + "Z",
            path=request.url.path
        ).dict()
    )

# Handler cho lỗi HTTP do lập trình viên chủ động tạo ra
@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    # Trả về lỗi với status code và message do mình định nghĩa
    return JSONResponse(
        status_code=exc.status_code,
        content=APIResponse(
            success=False, statusCode=exc.status_code, message=exc.detail,
            timestamp=datetime.utcnow().isoformat() + "Z", path=request.url.path
        ).dict()
    )

# Handler cho tất cả các lỗi không ngờ tới (Lỗi 500)
@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    # Ghi log lỗi để dev kiểm tra, nhưng giấu lỗi thật khỏi người dùng để bảo mật
    return JSONResponse(
        status_code=500,
        content=APIResponse(
            success=False, statusCode=500, message="He thong gap su co.",
            errors=str(exc), # Nên giấu 'errors' trong production
            timestamp=datetime.utcnow().isoformat() + "Z", path=request.url.path
        ).dict()
    )

# --- 4. CÁC API VÍ DỤ ---

# Ví dụ route thành công
@app.get("/api/data")
async def get_data(request: Request):
    return success_response(data={"id": 1, "name": "Sinh vien"}, message="Thanh cong", request=request)

# Ví dụ route gây lỗi 404
@app.get("/api/not-found")
async def trigger_404():
    raise HTTPException(status_code=404, detail="Khong tim thay tài nguyên")

# Ví dụ route gây lỗi 500 (Code crash)
@app.get("/api/crash")
async def trigger_500():
    return 1 / 0