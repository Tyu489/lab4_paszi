from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import crud, schemas, database, models
from .logging_config import logger
from .config import settings

app = FastAPI(title="Registration API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#models.Base.metadata.create_all(bind=database.engine)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        field = error["loc"][-1] if error["loc"] else "unknown"
        msg = error["msg"]
        errors.append({
            "field": field,
            "message": msg
        })
    
    error_message = "Ошибка валидации"
    if errors:
        error_message = errors[0]["message"]
        if "value is not a valid" in error_message:
            error_message = "Неверный формат данных"
        elif "ensure this value has at least" in error_message:
            if "password" in str(errors[0]["field"]):
                error_message = "Пароль должен быть не менее 8 символов"
            else:
                error_message = "Слишком короткое значение"
        elif "ensure this value has at most" in error_message:
            error_message = "Слишком длинное значение"
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": error_message,
            "errors": errors
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.get("/")
def read_root():
    return {"message": "Registration API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    try:
        existing_user = crud.get_user_by_login(db, user.login)
        if existing_user:
            logger.warning(f"Registration attempt with existing login: {user.login}")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Пользователь с таким логином уже существует"
            )
        
        db_user = crud.create_user(db, user)
        return db_user
    except ValueError as e:
        if str(e) == "Пользователь с таким логином уже существует":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )

@app.get("/api/docs")
def get_docs():
    return {"docs_url": "/docs"}