/**
 * DevMate API Client
 * Handles all API communication with the backend
 */

// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

/**
 * Generic API request function
 */
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const config = {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers
        },
        ...options
    };

    // Add credentials for session management
    config.credentials = 'include';

    try {
        const response = await fetch(url, config);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || `HTTP error! status: ${response.status}`);
        }

        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

/**
 * User API Functions
 */
const UserAPI = {
    // Get all users
    async getAll(filters = {}) {
        const params = new URLSearchParams(filters);
        return apiRequest(`/users?${params.toString()}`);
    },

    // Get user by ID
    async getById(userId) {
        return apiRequest(`/users/${userId}`);
    },

    // Search users
    async search(query) {
        return apiRequest(`/users/search?q=${encodeURIComponent(query)}`);
    },

    // Update user profile
    async update(userId, data) {
        return apiRequest(`/users/${userId}`, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    },

    // Add skill to user
    async addSkill(userId, skillData) {
        return apiRequest(`/users/${userId}/skills`, {
            method: 'POST',
            body: JSON.stringify(skillData)
        });
    }
};

/**
 * Project API Functions
 */
const ProjectAPI = {
    // Get all projects
    async getAll(filters = {}) {
        const params = new URLSearchParams(filters);
        return apiRequest(`/projects?${params.toString()}`);
    },

    // Get project by ID
    async getById(projectId) {
        return apiRequest(`/projects/${projectId}`);
    },

    // Get projects by user
    async getByUser(userId, params = {}) {
        const search = new URLSearchParams(params);
        return apiRequest(`/projects/user/${userId}?${search.toString()}`);
    },

    // Create new project
    async create(data) {
        return apiRequest('/projects', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },

    // Update project
    async update(projectId, data) {
        return apiRequest(`/projects/${projectId}`, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    },

    // Delete project
    async delete(projectId) {
        return apiRequest(`/projects/${projectId}`, {
            method: 'DELETE'
        });
    },

    // Join project (creates a join request)
    async join(projectId, message = '') {
        return apiRequest(`/projects/${projectId}/join`, {
            method: 'POST',
            body: JSON.stringify({ message })
        });
    },

    // Get join requests for a project (creator only)
    async getJoinRequests(projectId, status = 'pending') {
        return apiRequest(`/projects/${projectId}/join-requests?status=${status}`);
    },

    // Get my join requests (requests I sent)
    async getMyJoinRequests() {
        return apiRequest('/projects/join-requests/my-requests');
    },

    // Get all pending join requests for my projects (as creator)
    async getPendingJoinRequestsForMe() {
        return apiRequest('/projects/join-requests/pending-for-me');
    },

    // Accept a join request (creator only)
    async acceptJoinRequest(requestId) {
        return apiRequest(`/projects/join-requests/${requestId}/accept`, {
            method: 'POST'
        });
    },

    // Reject a join request (creator only)
    async rejectJoinRequest(requestId) {
        return apiRequest(`/projects/join-requests/${requestId}/reject`, {
            method: 'POST'
        });
    },

    // Leave project
    async leave(projectId) {
        return apiRequest(`/projects/${projectId}/leave`, {
            method: 'DELETE'
        });
    }
};

/**
 * Team API Functions
 */
const TeamAPI = {
    // Get user's teams
    async getMyTeams() {
        return apiRequest('/teams/my-teams');
    },

    // Get team members
    async getMembers(projectId) {
        return apiRequest(`/teams/${projectId}/members`);
    },

    // Add team member
    async addMember(projectId, userId, role = 'member') {
        return apiRequest(`/teams/${projectId}/members`, {
            method: 'POST',
            body: JSON.stringify({ user_id: userId, role })
        });
    },

    // Remove team member
    async removeMember(projectId, userId) {
        return apiRequest(`/teams/${projectId}/members/${userId}`, {
            method: 'DELETE'
        });
    }
};

/**
 * Demo/Public API Functions (No auth required)
 */
const DemoAPI = {
    // Get demo users (for testing)
    async getUsers() {
        return apiRequest('/demo/users');
    },

    // Health check
    async health() {
        return apiRequest('/health');
    }
};

/**
 * Auth API Functions
 */
const AuthAPI = {
    // Register
    async register({ name, email, password }) {
        return apiRequest('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ name, email, password })
        });
    },

    // Login with email/password
    async login({ email, password }) {
        return apiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
    },
    // Login with Google
    loginWithGoogle() {
        window.location.href = `${API_BASE_URL}/auth/google`;
    },

    // Login with GitHub
    loginWithGitHub() {
        window.location.href = `${API_BASE_URL}/auth/github`;
    },

    // Logout
    async logout() {
        return apiRequest('/auth/logout', {
            method: 'POST'
        });
    },

    // Get current user
    async getCurrentUser() {
        return apiRequest('/auth/me');
    }
};

/**
 * Export API client
 */
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { UserAPI, ProjectAPI, TeamAPI, AuthAPI, DemoAPI, apiRequest };
}

// Make APIs globally available
window.DevMateAPI = {
    users: UserAPI,
    projects: ProjectAPI,
    teams: TeamAPI,
    auth: AuthAPI,
    demo: DemoAPI
};

