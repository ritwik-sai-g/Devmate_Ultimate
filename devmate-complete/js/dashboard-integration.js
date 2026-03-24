/**
 * Dashboard Integration with Backend API
 * Updates the dashboard to use real data from the backend
 */

/**
 * Load recommended projects from API based on user's profile
 */
async function loadRecommendedProjects() {
    try {
        const currentUser = window.__currentUser;
        if (!currentUser) {
            console.log('User not authenticated, showing all projects');
            // Show all open projects if not authenticated
            const response = await window.DevMateAPI.projects.getAll({ status: 'open', per_page: 20 });
            if (response.projects && response.projects.length > 0) {
                updateRecommendedProjectsUI(response.projects);
            }
            return;
        }

        // Get user's skills
        const userSkills = [];
        if (currentUser.skills && Array.isArray(currentUser.skills)) {
            currentUser.skills.forEach(skill => {
                if (typeof skill === 'string') {
                    userSkills.push(skill.toLowerCase());
                } else if (skill && skill.skill) {
                    const skillName = typeof skill.skill === 'string' ? skill.skill : (skill.skill.name || '');
                    if (skillName) userSkills.push(skillName.toLowerCase());
                } else if (skill && skill.name) {
                    userSkills.push(skill.name.toLowerCase());
                }
            });
        }

        console.log('User skills:', userSkills);

        // Fetch all open projects
        const response = await window.DevMateAPI.projects.getAll({ status: 'open', per_page: 50 });
        
        if (!response.projects || response.projects.length === 0) {
            showEmptyProjectsState();
            return;
        }

        // Filter and rank projects based on user's skills
        let recommendedProjects = response.projects.map(project => {
            let matchScore = 0;
            const projectSkills = [];
            
            // Extract project skills
            if (project.required_skills && Array.isArray(project.required_skills)) {
                project.required_skills.forEach(skill => {
                    const skillName = typeof skill === 'string' ? skill : 
                                    (skill.skill ? (typeof skill.skill === 'string' ? skill.skill : skill.skill.name) : '') ||
                                    (skill.name || '');
                    if (skillName) {
                        projectSkills.push(skillName.toLowerCase());
                        // Check if it matches user's skills
                        if (userSkills.some(us => 
                            us.includes(skillName.toLowerCase()) || 
                            skillName.toLowerCase().includes(us) ||
                            us === skillName.toLowerCase()
                        )) {
                            matchScore += 1;
                        }
                    }
                });
            }

            // Also check tech_stack
            if (project.tech_stack && Array.isArray(project.tech_stack)) {
                project.tech_stack.forEach(tech => {
                    const techName = typeof tech === 'string' ? tech : (tech.name || '');
                    if (techName) {
                        projectSkills.push(techName.toLowerCase());
                        if (userSkills.some(us => 
                            us.includes(techName.toLowerCase()) || 
                            techName.toLowerCase().includes(us) ||
                            us === techName.toLowerCase()
                        )) {
                            matchScore += 1;
                        }
                    }
                });
            }

            return {
                ...project,
                matchScore,
                projectSkills
            };
        });

        // Sort by match score (highest first), then by creation date
        recommendedProjects.sort((a, b) => {
            if (b.matchScore !== a.matchScore) {
                return b.matchScore - a.matchScore;
            }
            return new Date(b.created_at || 0) - new Date(a.created_at || 0);
        });

        // Take top 10 recommended projects
        recommendedProjects = recommendedProjects.slice(0, 10);

        // Update UI
        if (recommendedProjects.length > 0) {
            updateRecommendedProjectsUI(recommendedProjects);
        } else {
            showEmptyProjectsState();
        }
    } catch (error) {
        console.error('Error loading recommended projects:', error);
        showEmptyProjectsState();
    }
}

/**
 * Show empty state when no projects are found
 */
function showEmptyProjectsState() {
    const container = document.getElementById('recommendedProjectsContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div style="text-align: center; padding: 3rem; color: var(--text-muted); width: 100%;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📋</div>
            <h3 style="color: var(--text-primary); margin-bottom: 0.5rem;">No Recommended Projects Yet</h3>
            <p style="margin-bottom: 1.5rem;">Check back later for projects matching your skills, or <a href="projects.html" style="color: var(--accent-primary);">browse all projects</a>.</p>
        </div>
    `;
}

/**
 * Update the projects section with real data
 */
function updateProjectsSection(users) {
    // Find the projects container
    const container = document.querySelector('.project-cards-horizontal');
    if (!container) return;
    
    // Clear existing content
    container.innerHTML = '';
    
    // Create project cards for users
    users.slice(0, 5).forEach(user => {
        const card = document.createElement('div');
        card.className = 'project-card-horizontal';
        card.innerHTML = `
            <div class="card-title">${user.name}</div>
            <div class="card-subtitle">${user.college || 'Student Developer'}</div>
            <div class="card-description">${user.bio || 'Passionate developer looking to collaborate'}</div>
            ${user.skills && user.skills.length > 0 ? `
                <div class="card-skills">
                    ${user.skills.slice(0, 3).map(skill => `
                        <span class="skill-tag">${skill.skill ? skill.skill.name : 'Skill'}</span>
                    `).join('')}
                </div>
            ` : ''}
            <div class="card-meta">
                <span>👤 ${user.college || 'Student'}</span>
                <span>📧 ${user.email}</span>
            </div>
        `;
        container.appendChild(card);
    });
}

/**
 * Update recommended projects UI with project cards
 */
function updateRecommendedProjectsUI(projects) {
    const container = document.getElementById('recommendedProjectsContainer');
    if (!container) return;
    
    container.innerHTML = '';
    
    if (projects.length === 0) {
        showEmptyProjectsState();
        return;
    }
    
    projects.forEach(project => {
        const card = document.createElement('div');
        card.className = 'project-card-horizontal';
        
        // Extract skills from required_skills and tech_stack
        const skills = [];
        if (project.required_skills && Array.isArray(project.required_skills)) {
            project.required_skills.forEach(s => {
                const skillName = typeof s === 'string' ? s : 
                                (s.skill ? (typeof s.skill === 'string' ? s.skill : s.skill.name) : '') ||
                                (s.name || '');
                if (skillName && !skills.includes(skillName)) skills.push(skillName);
            });
        }
        if (project.tech_stack && Array.isArray(project.tech_stack)) {
            project.tech_stack.forEach(t => {
                const techName = typeof t === 'string' ? t : (t.name || '');
                if (techName && !skills.includes(techName)) skills.push(techName);
            });
        }
        
        // Get member count
        const membersCount = project.current_members || 
                           (project.team_members ? project.team_members.length : 0) || 
                           (project.members_count || 0) || 0;
        
        // Get creator name
        const creatorName = project.creator ? 
                          (project.creator.name || project.creator.email || 'Unknown') :
                          (project.created_by_name || 'Unknown');
        
        // Truncate description
        const description = project.description || 'No description available.';
        const truncatedDesc = description.length > 120 ? description.substring(0, 120) + '...' : description;
        
        // Status badge
        const status = project.status || 'open';
        const statusClass = status === 'active' ? 'active' : (status === 'completed' ? 'completed' : 'open');
        
        card.innerHTML = `
            <h3 class="card-title">${project.title || 'Untitled Project'}</h3>
            ${skills.length > 0 ? `
                <div class="card-skills">
                    ${skills.slice(0, 4).map(skill => `<span class="skill-tag">${skill}</span>`).join('')}
                </div>
            ` : ''}
            <p class="card-description">${truncatedDesc}</p>
            <div class="card-meta">
                <span class="member-count">👥 ${membersCount} Member${membersCount !== 1 ? 's' : ''}</span>
                <span class="project-creator">by ${creatorName}</span>
            </div>
            <button class="btn btn-primary" onclick="event.stopPropagation(); window.open('projects.html?id=${project.id}', '_self');">View Project</button>
        `;
        
        // Make entire card clickable
        card.style.cursor = 'pointer';
        card.addEventListener('click', () => {
            window.location.href = `projects.html?id=${project.id}`;
        });
        
        container.appendChild(card);
    });
}

/**
 * Load user profile data
 */
async function loadUserProfile(userId) {
    try {
        const user = await window.DevMateAPI.users.getById(userId);
        updateUserProfileUI(user);
    } catch (error) {
        console.error('Error loading user profile:', error);
    }
}

/**
 * Update user profile UI
 */
function updateUserProfileUI(user) {
    // Update welcome message
    const welcomeElement = document.querySelector('.welcome-title');
    if (welcomeElement && user && user.name) {
        welcomeElement.textContent = `Welcome back, ${user.name}! 👋`;
    }
    
    // Update profile avatar
    const avatarElements = document.querySelectorAll('.profile-avatar, .avatar-large');
    avatarElements.forEach(avatar => {
        const initial = user.avatar || (user.name ? user.name[0].toUpperCase() : 'U');
        avatar.textContent = initial;
    });
}

/**
 * Test API connection on page load
 */
async function testAPIConnection() {
    try {
        const health = await window.DevMateAPI.demo.health();
        console.log('✅ API connected:', health);

        return true;
    } catch (error) {
        console.error('❌ API connection failed:', error);
        return false;
    }
}

/**
 * Initialize dashboard with API integration
 */
async function authInit() {
    try {
        window.__currentUser = await window.DevMateAPI.auth.getCurrentUser();
        
        // Update welcome message with current user's name
        if (window.__currentUser) {
            updateUserProfileUI(window.__currentUser);
        }
        
        return window.__currentUser;
    } catch (e) {
        window.__currentUser = null;
        return null;
    }
}

async function mockLogin() {
    try {
        await window.DevMateAPI // ensure api loaded
        await apiRequest('/auth/mock-login', { method: 'POST' });
        await authInit();
        // reload data after login
        initializeDashboardAPI();
    } catch (e) {
        console.error('Mock login failed:', e);
    }
}

async function initializeDashboardAPI() {
    console.log('🚀 Initializing Dashboard API Integration...');
    
    try {
        // Test API connection first
        const isConnected = await testAPIConnection();
        
        if (!isConnected) {
            console.warn('⚠️ API connection failed. Attempting to load projects anyway...');
            // Continue anyway - maybe API is slow to respond
        } else {
            console.log('✅ API connection successful!');
        }
        
        // Initialize auth state and load data
        const currentUser = await authInit();
        
        if (!currentUser) {
            console.log('ℹ️ Not authenticated. Showing general projects.');
            // Still load projects even if not authenticated
            await loadRecommendedProjects();
        } else {
            console.log('✅ Authenticated as:', currentUser.name || currentUser.email);
            // Load personalized recommended projects
            await loadRecommendedProjects();
        }
        
        // Load user profile if on profile page
        if (window.location.pathname.includes('profile.html')) {
            if (currentUser && currentUser.id) {
                loadUserProfile(currentUser.id);
            } else {
                loadUserProfile(1); // Load first user as demo
            }
        }
        
        console.log('✅ Dashboard initialization complete!');
    } catch (error) {
        console.error('❌ Error initializing dashboard:', error);
        // Show error state in UI
        const container = document.getElementById('recommendedProjectsContainer');
        if (container) {
            container.innerHTML = `
                <div style="text-align: center; padding: 3rem; color: var(--text-muted); width: 100%;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">⚠️</div>
                    <h3 style="color: var(--text-primary); margin-bottom: 0.5rem;">Unable to Load Projects</h3>
                    <p style="margin-bottom: 1.5rem;">Please check your connection and refresh the page.</p>
                    <button class="btn btn-primary" onclick="location.reload()">Refresh Page</button>
                </div>
            `;
        }
    }
}

// Wait for API to be available before initializing
function waitForAPI(callback, maxAttempts = 20) {
    if (window.DevMateAPI && window.DevMateAPI.projects) {
        callback();
    } else if (maxAttempts > 0) {
        setTimeout(() => waitForAPI(callback, maxAttempts - 1), 100);
    } else {
        console.error('DevMateAPI not available after waiting. Dashboard may not load properly.');
    }
}

// Initialize when DOM is ready and API is available
function initDashboardWhenReady() {
    waitForAPI(() => {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', initializeDashboardAPI);
        } else {
            // Small delay to ensure all scripts are loaded
            setTimeout(initializeDashboardAPI, 100);
        }
    });
}

// Start initialization
initDashboardWhenReady();

// Make functions globally available
window.DashboardAPI = {
    loadRecommendedProjects,
    loadUserProfile,
    testAPIConnection,
    loadRecommendedProjects,
    authInit,
    mockLogin,
    initializeDashboardAPI // Expose so it can be called manually if needed
};

