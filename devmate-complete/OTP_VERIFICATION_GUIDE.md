# Email OTP Verification Implementation Guide

## Overview
Email OTP verification has been implemented during the signup process. Users must verify their email address via a 6-digit OTP before proceeding to complete their profile.

## Features Implemented

### 1. **Three-Step Signup Flow with Email Verification**
   - **Step 1**: Email verification with OTP + Basic Info
     - User enters email
     - System sends 6-digit OTP to email
     - User verifies OTP
     - Only after verification can user fill in name, password, college, year, course, etc.
   
   - **Step 2**: Skills selection (unchanged)
   
   - **Step 3**: Interests & bio (unchanged)
   - **Final**: User details saved to database only after all steps complete

### 2. **Backend Implementation**

#### New Endpoints:
- `POST /api/auth/register/send-otp` - Send OTP to email
  ```json
  Request: { "email": "user@example.com" }
  Response: { "message": "OTP sent successfully", "email": "...", "expires_in_minutes": 10 }
  ```

- `POST /api/auth/register/verify-otp` - Verify OTP and save Step 1 data
  ```json
  Request: {
    "email": "user@example.com",
    "otp": "123456",
    "fullName": "John Doe",
    "password": "password123",
    "college": "srm",
    "year": "3",
    "course": "cse",
    "linkedin": "https://linkedin.com/in/johndoe",
    "github": "https://github.com/johndoe"
  }
  Response: { "message": "Email verified successfully", "email": "...", "verified": true }
  ```

- `POST /api/auth/register/save-step-2` - Save skills temporarily
  ```json
  Request: {
    "email": "user@example.com",
    "skills": ["python", "javascript", "react"]
  }
  Response: { "message": "Skills saved successfully", "email": "..." }
  ```

- `POST /api/auth/register/complete` - Complete registration and save to database
  ```json
  Request: {
    "email": "user@example.com",
    "interests": ["hackathons", "startup"],
    "bio": "Passionate developer..."
  }
  Response: { "message": "Registration completed successfully", "user": {...} }
  ```

#### New Database Model:
```python
class EmailVerification(db.Model):
    - id (Integer, Primary Key)
    - email (String, Unique)
    - otp (String, 6 digits)
    - is_verified (Boolean, default=False)
    - full_name, password_hash, college, year, course (String/Integer)
    - linkedin_url, github_username (String)
    - skills, interests (JSON arrays)
    - bio (Text)
    - created_at (DateTime)
    - expires_at (DateTime) - OTP expires after 10 minutes
    - verified_at (DateTime)
```

### 3. **Frontend Implementation**

#### Step 1 UI Changes:
- **Email Verification Section** (highlighted)
  - Email input field
  - "Send OTP" button
  - Shows status messages (sending, sent, error)
  
- **OTP Verification Section** (hidden until OTP sent)
  - OTP input field (6 digits only)
  - "Verify" button
  - Displays expiry time (10 minutes)
  - Error messages if OTP invalid/expired
  
- **Verification Status** (shown after successful verification)
  - Green checkmark + success message
  
- **Main Form Fields** (disabled until email verified)
  - All remaining fields (name, password, college, etc.) are disabled with 50% opacity
  - "Continue" button is disabled and grayed out
  - After OTP verification:
    - Fields become enabled (100% opacity)
    - Button enabled
    - Both email and OTP fields disabled to prevent changes

#### JavaScript Changes:
- `sendOtp()` - Send OTP to entered email
- `verifyOtp()` - Verify OTP and save Step 1 data
- `nextStep(step)` - Enhanced to check email verification before allowing Step 1 → Step 2
- `completeOnboarding()` - Updated to use new 3-endpoint flow

## Configuration Required

### Email Setup (Optional for Development)
For production, configure these environment variables in `.env`:

```env
# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=noreply@devmate.com

# OTP Configuration
OTP_EXPIRY_MINUTES=10
```

**Note**: In development mode without email config, OTPs are logged to console:
```
[DEV MODE] OTP for user@example.com: 123456
```

### Database Migration
Run migration to create `email_verifications` table:
```bash
cd backend
flask db upgrade
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

This installs Flask-Mail (0.9.1) required for sending emails.

## User Flow Diagram
```
Step 1: Email Verification
├── Enter Email
├── Click "Send OTP"
├── Check Email for OTP
├── Enter OTP + Fill Form (name, password, college, year, course, etc.)
├── Click "Verify"
└── Email Verified ✓

Step 2: Skills Selection
├── Select Skills
└── Continue

Step 3: Interests & Bio
├── Select Interests
├── Add Bio
└── Complete Setup ✓

Result: User Created in Database with all data
```

## Error Handling
- **OTP Expired**: "OTP has expired. Please request a new one"
- **Invalid OTP**: "Invalid OTP"
- **Email Already Exists**: "Email already registered"
- **Missing Fields**: "Please fill all required fields in the form"
- **Invalid Password**: "Password must be at least 6 characters"
- **Network Error**: Displayed with proper error messages

## Security Features
1. **OTP Expiry**: 10 minutes (configurable)
2. **Password Hashing**: PBKDF2:SHA256
3. **Email Validation**: Standard email format check
4. **Database Cleanup**: Verification records deleted after successful registration
5. **No Duplicate Emails**: Checked during OTP send and registration completion

## Testing
### Manual Testing Steps:
1. Navigate to `/pages/onboarding.html`
2. Enter email → Click "Send OTP"
3. Check console/email for OTP (in dev mode, check console logs)
4. Enter OTP + fill form fields
5. Click "Verify"
6. Verify form fields become enabled
7. Continue through Steps 2 & 3
8. Check database for new user record

### Test OTP (Development):
```bash
# In development, use OTP from console output
# Example: [DEV MODE] OTP for test@example.com: 123456
```

## Future Enhancements
1. Add email verification resend limit (prevent spam)
2. Add CAPTCHA for additional security
3. Add SMS OTP as alternative
4. Add email confirmation after registration
5. Add account lockout after failed attempts
6. Implement 2FA for login

## Support
For issues or questions:
- Check Flask-Mail documentation: https://flask-mail.readthedocs.io/
- Review updated API_ENDPOINTS.md for endpoint details
- Check browser console for JavaScript errors
