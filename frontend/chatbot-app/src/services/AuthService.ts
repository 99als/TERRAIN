import AsyncStorage from '@react-native-async-storage/async-storage';
import { User } from '../types';

// Backend API URL - change this to match your Firebase Functions URL
const API_BASE_URL = 'https://us-central1-team89-chatbot-dev.cloudfunctions.net';

class AuthService {
  private static instance: AuthService;
  private currentUser: User | null = null;
  private cachedPasswords: { employeePassword: string; adminPassword: string } | null = null;

  private constructor() {}

  public static getInstance(): AuthService {
    if (!AuthService.instance) {
      AuthService.instance = new AuthService();
    }
    return AuthService.instance;
  }

  /**
   * Fetch current passwords from Firestore
   * @returns Promise<{employeePassword: string, adminPassword: string}>
   */
  private async fetchPasswords(): Promise<{ employeePassword: string; adminPassword: string }> {
    // Return cached passwords if available
    if (this.cachedPasswords) {
      return this.cachedPasswords;
    }

    try {
      console.log('Fetching passwords from:', `${API_BASE_URL}/get_passwords`);
      
      const response = await fetch(`${API_BASE_URL}/get_passwords`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        console.warn(`Failed to fetch passwords: HTTP ${response.status}`);
        throw new Error('Failed to fetch passwords from server');
      }

      const data = await response.json();
      console.log('Passwords fetched successfully');
      
      this.cachedPasswords = {
        employeePassword: data.employeePassword,
        adminPassword: data.adminPassword,
      };
      
      return this.cachedPasswords;
    } catch (error) {
      console.warn('Error fetching passwords from server, using fallback defaults:', error);
      
      // Fallback to default passwords if fetch fails
      // This allows the app to work even if the backend is not deployed yet
      const fallbackPasswords = {
        employeePassword: 'emp',
        adminPassword: 'adm',
      };
      
      this.cachedPasswords = fallbackPasswords;
      return fallbackPasswords;
    }
  }

  /**
   * Authenticate user with name and password
   * @param name - User's name (any non-empty string is accepted)
   * @param password - Either employee or admin password
   * @returns Promise<User | null> - User object if successful, null if failed
   */
  async login(name: string, password: string): Promise<User | null> {
    // Validate inputs
    if (!name.trim()) {
      throw new Error('Name is required');
    }

    if (!password.trim()) {
      throw new Error('Password is required');
    }

    // Fetch current passwords from Firestore
    const passwords = await this.fetchPasswords();

    // Check password and determine role
    let role: 'employee' | 'admin';
    
    if (password === passwords.employeePassword) {
      role = 'employee';
    } else if (password === passwords.adminPassword) {
      role = 'admin';
    } else {
      throw new Error('Invalid password');
    }

    // Create user object
    const user: User = {
      name: name.trim(),
      role,
      loginTimestamp: new Date().toISOString(),
    };

    // Store user data
    this.currentUser = user;
    await this.saveUserToStorage(user);
    
    // Log the login for tracking
    await this.logUserLogin(user);

    return user;
  }

  /**
   * Logout current user
   */
  async logout(): Promise<void> {
    if (this.currentUser) {
      await this.logUserLogout(this.currentUser);
    }
    
    this.currentUser = null;
    await AsyncStorage.removeItem('currentUser');
  }

  /**
   * Get current authenticated user
   */
  getCurrentUser(): User | null {
    return this.currentUser;
  }

  /**
   * Check if user is authenticated
   */
  isAuthenticated(): boolean {
    return this.currentUser !== null;
  }

  /**
   * Check if current user is admin
   */
  isAdmin(): boolean {
    return this.currentUser?.role === 'admin';
  }

  /**
   * Restore user session from storage (call on app startup)
   */
  async restoreSession(): Promise<User | null> {
    try {
      const userData = await AsyncStorage.getItem('currentUser');
      if (userData) {
        const user: User = JSON.parse(userData);
        this.currentUser = user;
        return user;
      }
    } catch (error) {
      console.error('Error restoring session:', error);
    }
    return null;
  }

  /**
   * Save user to local storage
   */
  private async saveUserToStorage(user: User): Promise<void> {
    try {
      await AsyncStorage.setItem('currentUser', JSON.stringify(user));
    } catch (error) {
      console.error('Error saving user to storage:', error);
    }
  }

  /**
   * Log user login for tracking/analytics
   */
  private async logUserLogin(user: User): Promise<void> {
    try {
      const loginLog = {
        name: user.name,
        role: user.role,
        action: 'login',
        timestamp: user.loginTimestamp,
      };

      // Get existing logs
      const existingLogs = await AsyncStorage.getItem('userLogs');
      const logs = existingLogs ? JSON.parse(existingLogs) : [];
      
      // Add new log
      logs.push(loginLog);
      
      // Keep only last 100 logs to prevent storage bloat
      if (logs.length > 100) {
        logs.splice(0, logs.length - 100);
      }
      
      await AsyncStorage.setItem('userLogs', JSON.stringify(logs));
    } catch (error) {
      console.error('Error logging user login:', error);
    }
  }

  /**
   * Log user logout
   */
  private async logUserLogout(user: User): Promise<void> {
    try {
      const logoutLog = {
        name: user.name,
        role: user.role,
        action: 'logout',
        timestamp: new Date().toISOString(),
      };

      const existingLogs = await AsyncStorage.getItem('userLogs');
      const logs = existingLogs ? JSON.parse(existingLogs) : [];
      logs.push(logoutLog);
      
      if (logs.length > 100) {
        logs.splice(0, logs.length - 100);
      }
      
      await AsyncStorage.setItem('userLogs', JSON.stringify(logs));
    } catch (error) {
      console.error('Error logging user logout:', error);
    }
  }

  /**
   * Get user logs (admin only feature)
   */
  async getUserLogs(): Promise<any[]> {
    if (!this.isAdmin()) {
      throw new Error('Access denied: Admin privileges required');
    }

    try {
      const logs = await AsyncStorage.getItem('userLogs');
      return logs ? JSON.parse(logs) : [];
    } catch (error) {
      console.error('Error getting user logs:', error);
      return [];
    }
  }
}

export default AuthService;
