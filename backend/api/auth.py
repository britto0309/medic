"""
Authentication Routes - Signup, Login, JWT
"""

from datetime import datetime, timedelta
from typing import Optional

from auth_utils import create_access_token, get_password_hash, verify_password
from database import HealthProfile, User, get_db
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, ValidationError
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


# Pydantic models
class SignupRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: str
    name: Optional[str] = None
    has_bp: bool = False
    has_sugar: bool = False


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict


@router.post("/signup", response_model=TokenResponse)
async def signup(request: SignupRequest, db: Session = Depends(get_db)):
    """
    Patient signup with email, password, and disease information
    
    Creates user account and health profile
    """
    try:
        # Validate that at least email OR phone is provided
        if not request.email and not request.phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please provide either an email address or phone number"
            )
        
        # Validate password length
        if len(request.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 6 characters long"
            )
        
        # Validate at least one disease selected
        if not request.has_bp and not request.has_sugar:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please select at least one disease to monitor (BP or Sugar)"
            )
        
        # Validate phone format if provided
        if request.phone:
            # Remove any spaces, dashes, or parentheses
            clean_phone = request.phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
            # Check if it starts with + or country code
            if not clean_phone.startswith("+"):
                clean_phone = "+91" + clean_phone  # Default to India
            request.phone = clean_phone
            
            # Check if phone already exists
            existing_phone = db.query(User).filter(User.phone == request.phone).first()
            if existing_phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Phone number already registered. Please login or use a different number."
                )
        
        # Check if email already exists (only if email is provided)
        if request.email:
            existing_user = db.query(User).filter(User.email == request.email).first()
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered. Please login or use a different email."
                )
        
        # Clean name field (convert empty string to None)
        name = request.name if request.name and request.name.strip() else None
        
        # Create new user
        hashed_password = get_password_hash(request.password)
        new_user = User(
            email=request.email if request.email else None,
            phone=request.phone if request.phone else None,
            hashed_password=hashed_password,
            name=name,
            is_active=True
        )
        db.add(new_user)
        db.flush()  # Flush to get user ID without committing yet
        
        # Create health profile with first checkup scheduled 30 days from now
        next_checkup = datetime.utcnow().date() + timedelta(days=30)
        # Use email if available, otherwise use phone for identification
        contact = new_user.email if new_user.email else new_user.phone
        health_profile = HealthProfile(
            user_id=new_user.id,
            email=contact,
            has_bp=request.has_bp,
            has_sugar=request.has_sugar,
            checkup_frequency_days=30,
            next_checkup_date=next_checkup,
            bp_done=False,
            sugar_done=False
        )
        db.add(health_profile)
        
        # Commit both operations together
        db.commit()
        db.refresh(new_user)
        
        # Generate JWT token using email or phone as subject
        token_subject = new_user.email if new_user.email else new_user.phone
        access_token = create_access_token(
            data={"sub": token_subject, "user_id": new_user.id}
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": new_user.id,
                "email": new_user.email,
                "phone": new_user.phone,
                "name": new_user.name,
                "has_bp": request.has_bp,
                "has_sugar": request.has_sugar
            }
        }
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    
    except IntegrityError as e:
        # Handle database constraint violations
        db.rollback()
        error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
        if "UNIQUE constraint" in error_msg or "unique" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered. Please login or use a different email."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error occurred. Please try again."
            )
    
    except SQLAlchemyError as e:
        # Handle other database errors
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
    
    except Exception as e:
        # Catch-all for unexpected errors
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Signup failed: {str(e)}"
        )



@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Patient login with email and password
    
    Returns JWT token for authenticated access
    """
    # Find user
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    # Get health profile
    health_profile = db.query(HealthProfile).filter(
        HealthProfile.user_id == user.id
    ).first()
    
    # Generate JWT token
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "has_bp": health_profile.has_bp if health_profile else False,
            "has_sugar": health_profile.has_sugar if health_profile else False
        }
    }


@router.get("/verify")
async def verify_token(token: str, db: Session = Depends(get_db)):
    """Verify JWT token validity"""
    from auth_utils import decode_access_token
    
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return {"valid": True, "email": email, "user_id": user.id}
