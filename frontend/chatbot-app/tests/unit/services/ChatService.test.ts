import axios from 'axios';
import ChatService from '../../../src/services/ChatService';
import { ApiResponse } from '../../../src/types';

// Mock axios
jest.mock('axios');
const mockedAxios = axios as jest.Mocked<typeof axios>;

describe('ChatService', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('sendMessage', () => {
    it('should send message successfully', async () => {
      const mockResponse: ApiResponse = {
        response: 'Bot response',
        conversation_id: 'conv_123',
        timestamp: '2024-01-01T12:00:00Z',
      };

      mockedAxios.post.mockResolvedValueOnce({ data: mockResponse });

      const result = await ChatService.sendMessage('Hello');

      expect(mockedAxios.post).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message',
        {
          message: 'Hello',
          conversation_id: undefined,
          userId: 'admin',
        }
      );
      expect(result).toEqual(mockResponse);
    });

    it('should send message with conversation ID and custom user ID', async () => {
      const mockResponse: ApiResponse = {
        response: 'Bot response',
        conversation_id: 'conv_123',
        timestamp: '2024-01-01T12:00:00Z',
      };

      mockedAxios.post.mockResolvedValueOnce({ data: mockResponse });

      const result = await ChatService.sendMessage('Hello', 'conv_123', 'user_456');

      expect(mockedAxios.post).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message',
        {
          message: 'Hello',
          conversation_id: 'conv_123',
          userId: 'user_456',
        }
      );
      expect(result).toEqual(mockResponse);
    });

    it('should handle send message error', async () => {
      mockedAxios.post.mockRejectedValueOnce(new Error('Network error'));

      await expect(ChatService.sendMessage('Hello')).rejects.toThrow('Failed to send message');
    });

    it('should log error when request fails', async () => {
      const consoleSpy = jest.spyOn(console, 'error').mockImplementation();
      mockedAxios.post.mockRejectedValueOnce(new Error('Network error'));

      try {
        await ChatService.sendMessage('Hello');
      } catch (error) {
        // Expected to throw
      }

      expect(consoleSpy).toHaveBeenCalledWith('Error sending message:', expect.any(Error));
      consoleSpy.mockRestore();
    });
  });

  describe('getConversations', () => {
    it('should fetch conversations with default parameters', async () => {
      const mockConversations = {
        conversations: [
          { id: '1', title: 'Chat 1' },
          { id: '2', title: 'Chat 2' },
        ],
      };

      mockedAxios.get.mockResolvedValueOnce({ data: mockConversations });

      const result = await ChatService.getConversations();

      expect(mockedAxios.get).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message',
        {
          params: {
            action: 'get_conversations',
            userId: 'admin',
            limit: 50,
            messageLimit: 5,
          },
        }
      );
      expect(result).toEqual(mockConversations);
    });

    it('should fetch conversations with custom parameters', async () => {
      const mockConversations = { conversations: [] };

      mockedAxios.get.mockResolvedValueOnce({ data: mockConversations });

      const result = await ChatService.getConversations('user_123', 10, 3);

      expect(mockedAxios.get).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message',
        {
          params: {
            action: 'get_conversations',
            userId: 'user_123',
            limit: 10,
            messageLimit: 3,
          },
        }
      );
      expect(result).toEqual(mockConversations);
    });

    it('should handle get conversations error', async () => {
      mockedAxios.get.mockRejectedValueOnce(new Error('Network error'));

      await expect(ChatService.getConversations()).rejects.toThrow('Failed to fetch conversations');
    });
  });

  describe('getConversationWithAllMessages', () => {
    it('should fetch full conversation', async () => {
      const mockConversation = {
        conversation: { id: 'conv_123' },
        messages: [{ id: '1', text: 'Hello' }],
      };

      mockedAxios.get.mockResolvedValueOnce({ data: mockConversation });

      const result = await ChatService.getConversationWithAllMessages('conv_123');

      expect(mockedAxios.get).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message',
        {
          params: {
            action: 'get_conversation_full',
            conversationId: 'conv_123',
            userId: 'admin',
          },
        }
      );
      expect(result).toEqual(mockConversation);
    });

    it('should fetch full conversation with custom user ID', async () => {
      const mockConversation = { conversation: {}, messages: [] };

      mockedAxios.get.mockResolvedValueOnce({ data: mockConversation });

      const result = await ChatService.getConversationWithAllMessages('conv_123', 'user_456');

      expect(mockedAxios.get).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message',
        {
          params: {
            action: 'get_conversation_full',
            conversationId: 'conv_123',
            userId: 'user_456',
          },
        }
      );
      expect(result).toEqual(mockConversation);
    });

    it('should handle get full conversation error', async () => {
      mockedAxios.get.mockRejectedValueOnce(new Error('Network error'));

      await expect(ChatService.getConversationWithAllMessages('conv_123')).rejects.toThrow(
        'Failed to fetch full conversation'
      );
    });
  });

  describe('getConversationDetails', () => {
    it('should fetch conversation details', async () => {
      const mockDetails = { id: 'conv_123', title: 'Test Chat', messageCount: 5 };

      mockedAxios.get.mockResolvedValueOnce({ data: mockDetails });

      const result = await ChatService.getConversationDetails('conv_123');

      expect(mockedAxios.get).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/get_conversation_details',
        {
          params: {
            conversationId: 'conv_123',
            userId: 'admin',
          },
        }
      );
      expect(result).toEqual(mockDetails);
    });

    it('should fetch conversation details with custom user ID', async () => {
      const mockDetails = { id: 'conv_123' };

      mockedAxios.get.mockResolvedValueOnce({ data: mockDetails });

      const result = await ChatService.getConversationDetails('conv_123', 'user_456');

      expect(mockedAxios.get).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/get_conversation_details',
        {
          params: {
            conversationId: 'conv_123',
            userId: 'user_456',
          },
        }
      );
      expect(result).toEqual(mockDetails);
    });

    it('should handle get conversation details error', async () => {
      mockedAxios.get.mockRejectedValueOnce(new Error('Network error'));

      await expect(ChatService.getConversationDetails('conv_123')).rejects.toThrow(
        'Failed to fetch conversation details'
      );
    });
  });

  describe('deleteConversation', () => {
    it('should delete conversation successfully', async () => {
      mockedAxios.delete.mockResolvedValueOnce({ data: { success: true } });

      await ChatService.deleteConversation('conv_123');

      expect(mockedAxios.delete).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_delete_conversation?conversation_id=conv_123'
      );
    });

    it('should handle delete conversation error', async () => {
      mockedAxios.delete.mockRejectedValueOnce(new Error('Network error'));

      await expect(ChatService.deleteConversation('conv_123')).rejects.toThrow(
        'Failed to delete conversation'
      );
    });

    it('should log error when delete fails', async () => {
      const consoleSpy = jest.spyOn(console, 'error').mockImplementation();
      mockedAxios.delete.mockRejectedValueOnce(new Error('Network error'));

      try {
        await ChatService.deleteConversation('conv_123');
      } catch (error) {
        // Expected to throw
      }

      expect(consoleSpy).toHaveBeenCalledWith('Error deleting conversation:', expect.any(Error));
      consoleSpy.mockRestore();
    });
  });

  describe('checkHealth', () => {
    it('should return true when health check passes', async () => {
      mockedAxios.get.mockResolvedValueOnce({
        data: { status: 'healthy', message: 'API is running' },
      });

      const result = await ChatService.checkHealth();

      expect(mockedAxios.get).toHaveBeenCalledWith(
        'https://us-central1-team89-chatbot-dev.cloudfunctions.net/health_check'
      );
      expect(result).toBe(true);
    });

    it('should return false when health check returns unhealthy status', async () => {
      mockedAxios.get.mockResolvedValueOnce({
        data: { status: 'unhealthy', message: 'Service down' },
      });

      const result = await ChatService.checkHealth();

      expect(result).toBe(false);
    });

    it('should return false when health check fails', async () => {
      mockedAxios.get.mockRejectedValueOnce(new Error('Network error'));

      const result = await ChatService.checkHealth();

      expect(result).toBe(false);
    });

    it('should log error when health check fails', async () => {
      const consoleSpy = jest.spyOn(console, 'error').mockImplementation();
      mockedAxios.get.mockRejectedValueOnce(new Error('Network error'));

      await ChatService.checkHealth();

      expect(consoleSpy).toHaveBeenCalledWith('Health check failed:', expect.any(Error));
      consoleSpy.mockRestore();
    });
  });

  describe('Service Configuration', () => {
    it('should use correct base URL', () => {
      expect(ChatService).toBeDefined();
      // Since baseURL is private, we test it indirectly through API calls
    });

    it('should be a singleton instance', () => {
      // ChatService is exported as a singleton instance
      expect(ChatService).toBeDefined();
      expect(typeof ChatService.sendMessage).toBe('function');
      expect(typeof ChatService.getConversations).toBe('function');
    });
  });

  describe('Error Handling', () => {
    it('should handle axios errors gracefully', async () => {
      const axiosError = {
        response: {
          status: 500,
          data: { error: 'Internal server error' },
        },
        message: 'Request failed with status code 500',
      };

      mockedAxios.post.mockRejectedValueOnce(axiosError);

      await expect(ChatService.sendMessage('Hello')).rejects.toThrow('Failed to send message');
    });

    it('should handle network errors', async () => {
      const networkError = new Error('Network Error');
      networkError.name = 'NetworkError';

      mockedAxios.get.mockRejectedValueOnce(networkError);

      await expect(ChatService.getConversations()).rejects.toThrow('Failed to fetch conversations');
    });

    it('should handle timeout errors', async () => {
      const timeoutError = new Error('timeout of 10000ms exceeded');
      timeoutError.name = 'TimeoutError';

      mockedAxios.get.mockRejectedValueOnce(timeoutError);

      const result = await ChatService.checkHealth();
      expect(result).toBe(false);
    });
  });
});
