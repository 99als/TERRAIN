import { Message, Conversation, ApiResponse, User, AuthContextType } from '../../../src/types';

describe('Type Interfaces', () => {
  describe('Message interface', () => {
    it('should accept valid Message object', () => {
      const message: Message = {
        id: '123',
        text: 'Hello world',
        isUser: true,
        timestamp: '2024-01-01T00:00:00Z',
      };

      expect(message.id).toBe('123');
      expect(message.text).toBe('Hello world');
      expect(message.isUser).toBe(true);
      expect(message.timestamp).toBe('2024-01-01T00:00:00Z');
    });

    it('should accept Message with optional properties', () => {
      const message: Message = {
        id: '456',
        text: 'Bot response',
        isUser: false,
        timestamp: '2024-01-01T00:01:00Z',
        conversationId: 'conv-123',
        responseTime: 1500,
      };

      expect(message.conversationId).toBe('conv-123');
      expect(message.responseTime).toBe(1500);
    });
  });

  describe('Conversation interface', () => {
    it('should accept valid Conversation object', () => {
      const conversation: Conversation = {
        id: 'conv-1',
        title: 'Test Conversation',
        lastMessage: 'Hello',
        timestamp: '2024-01-01T00:00:00Z',
        messages: [
          {
            id: '1',
            text: 'Hello',
            isUser: true,
            timestamp: '2024-01-01T00:00:00Z',
          },
        ],
      };

      expect(conversation.id).toBe('conv-1');
      expect(conversation.title).toBe('Test Conversation');
      expect(conversation.messages).toHaveLength(1);
      expect(conversation.messages[0].text).toBe('Hello');
    });

    it('should accept Conversation with empty messages', () => {
      const conversation: Conversation = {
        id: 'conv-2',
        title: 'Empty Conversation',
        lastMessage: '',
        timestamp: '2024-01-01T00:00:00Z',
        messages: [],
      };

      expect(conversation.messages).toHaveLength(0);
    });
  });

  describe('ApiResponse interface', () => {
    it('should accept valid ApiResponse object', () => {
      const response: ApiResponse = {
        response: 'API response text',
        conversation_id: 'conv-123',
        timestamp: '2024-01-01T00:00:00Z',
      };

      expect(response.response).toBe('API response text');
      expect(response.conversation_id).toBe('conv-123');
      expect(response.timestamp).toBe('2024-01-01T00:00:00Z');
    });

    it('should accept ApiResponse with error', () => {
      const response: ApiResponse = {
        response: 'Error occurred',
        conversation_id: 'conv-123',
        timestamp: '2024-01-01T00:00:00Z',
        error: true,
      };

      expect(response.error).toBe(true);
    });
  });

  describe('User interface', () => {
    it('should accept valid User object with employee role', () => {
      const user: User = {
        name: 'John Doe',
        role: 'employee',
        loginTimestamp: '2024-01-01T00:00:00Z',
      };

      expect(user.name).toBe('John Doe');
      expect(user.role).toBe('employee');
      expect(user.loginTimestamp).toBe('2024-01-01T00:00:00Z');
    });

    it('should accept valid User object with admin role', () => {
      const user: User = {
        name: 'Jane Admin',
        role: 'admin',
        loginTimestamp: '2024-01-01T00:00:00Z',
      };

      expect(user.role).toBe('admin');
    });
  });

  describe('AuthContextType interface', () => {
    it('should accept valid AuthContextType object', () => {
      const mockLogin = jest.fn().mockResolvedValue(true);
      const mockLogout = jest.fn();

      const authContext: AuthContextType = {
        user: {
          name: 'Test User',
          role: 'employee',
          loginTimestamp: '2024-01-01T00:00:00Z',
        },
        login: mockLogin,
        logout: mockLogout,
        isAuthenticated: true,
      };

      expect(authContext.user?.name).toBe('Test User');
      expect(authContext.isAuthenticated).toBe(true);
      expect(typeof authContext.login).toBe('function');
      expect(typeof authContext.logout).toBe('function');
    });

    it('should accept AuthContextType with null user', () => {
      const mockLogin = jest.fn().mockResolvedValue(false);
      const mockLogout = jest.fn();

      const authContext: AuthContextType = {
        user: null,
        login: mockLogin,
        logout: mockLogout,
        isAuthenticated: false,
      };

      expect(authContext.user).toBeNull();
      expect(authContext.isAuthenticated).toBe(false);
    });
  });

  describe('Type Validation Edge Cases', () => {
    it('should handle empty strings in required fields', () => {
      const message: Message = {
        id: '',
        text: '',
        isUser: false,
        timestamp: '',
      };

      expect(message.id).toBe('');
      expect(message.text).toBe('');
      expect(message.timestamp).toBe('');
    });

    it('should handle special characters in text fields', () => {
      const message: Message = {
        id: 'msg-123',
        text: 'Text with émojis 🚀 and symbols @#$%',
        isUser: true,
        timestamp: '2024-01-01T00:00:00Z',
      };

      expect(message.text).toContain('🚀');
      expect(message.text).toContain('@#$%');
    });

    it('should handle very long text', () => {
      const longText = 'A'.repeat(10000);
      const message: Message = {
        id: 'msg-long',
        text: longText,
        isUser: true,
        timestamp: '2024-01-01T00:00:00Z',
      };

      expect(message.text).toHaveLength(10000);
    });
  });
});
