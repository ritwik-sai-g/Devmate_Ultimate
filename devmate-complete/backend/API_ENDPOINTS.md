# DevMate API Endpoints

## Base URL
`http://localhost:5001`

## Public Endpoints (No Auth Required)

### Health Check
- **GET** `/api/health`
- Returns: Server status

### Demo Endpoints (For Testing)
- **GET** `/api/demo/users`
- Returns: Sample users without authentication

---

## Protected Endpoints (Require Authentication)

### Authentication
- **GET** `/api/auth/google` - Google OAuth login
- **GET** `/api/auth/github` - GitHub OAuth login
- **GET** `/api/auth/callback/google` - Google callback
- **GET** `/api/auth/callback/github` - GitHub callback
- **POST** `/api/auth/logout` - Logout user
- **GET** `/api/auth/me` - Get current user info

### Users
- **GET** `/api/users` - Get all users (with filters)
  - Query params: `college`, `search`, `page`, `per_page`
- **GET** `/api/users/:id` - Get user by ID
- **PUT** `/api/users/:id` - Update user profile
- **POST** `/api/users/:id/skills` - Add skill to user
- **GET** `/api/users/search?q=query` - Search users

### Projects
- **GET** `/api/projects` - Get all projects (with filters)
  - Query params: `status`, `college`, `search`, `page`, `per_page`
- **GET** `/api/projects/:id` - Get project by ID
- **POST** `/api/projects` - Create new project
  - Body: `{ "title": "...", "description": "...", "status": "open", "members_needed": 3 }`
- **PUT** `/api/projects/:id` - Update project
- **DELETE** `/api/projects/:id` - Delete project
- **POST** `/api/projects/:id/join` - Join project team
- **DELETE** `/api/projects/:id/leave` - Leave project team

### Teams
- **GET** `/api/teams/my-teams` - Get user's teams
- **GET** `/api/teams/:project_id/members` - Get team members
- **POST** `/api/teams/:project_id/members` - Add team member
- **DELETE** `/api/teams/:project_id/members/:user_id` - Remove team member

---

## Response Format

All responses are in JSON format:

```json
{
  "data": [...],
  "total": 10,
  "page": 1,
  "per_page": 20
}
```

Error responses:

```json
{
  "error": "Error message here"
}
```

---

## Testing with cURL

### Health Check
```bash
curl http://localhost:5001/api/health
```

### Get Demo Users
```bash
curl http://localhost:5001/api/demo/users
```

### Get All Users (requires auth)
```bash
curl http://localhost:5001/api/users \
  -H "Cookie: session=your-session-cookie"
```

---

## Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized (Authentication required)
- `403` - Forbidden (No permission)
- `404` - Not Found
- `500` - Internal Server Error

