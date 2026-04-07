import axios from 'axios';
import { ApiResponse } from '../types';

// Firebase Functions URL - always use production since we deploy to cloud
const API_BASE_URL = 'https://us-central1-team89-chatbot-dev.cloudfunctions.net';

class ChatService {
  private baseURL: string;

  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async sendMessage(message: string, conversationId?: string, userId: string = 'admin'): Promise<ApiResponse> {
    try {
      const response = await axios.post(`${this.baseURL}/chat_message`, {
        message,
        conversation_id: conversationId,
        userId: userId,
      });

      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw new Error('Failed to send message');
    }
  }

  async getConversations(userId: string = 'admin', limit: number = 50, messageLimit: number = 5): Promise<any> {
    try {
      const response = await axios.get(`${this.baseURL}/chat_message`, {
        params: {
          action: 'get_conversations',
          userId: userId,
          limit: limit,
          messageLimit: messageLimit
        }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching conversations:', error);
      throw new Error('Failed to fetch conversations');
    }
  }

  async getAllUserConversations(limit: number = 50): Promise<any> {
    try {
      const response = await axios.get(`${this.baseURL}/get_all_user_conversations`, {
        params: {
          limit: limit
        }
      });
      
      return response.data;
    } catch (error) {
      console.error('❌ Error fetching all user conversations:', error);
      if (axios.isAxiosError(error)) {
        console.error('❌ Response status:', error.response?.status);
        console.error('❌ Response data:', error.response?.data);
        console.error('❌ Request URL:', error.config?.url);
      }
      throw new Error('Failed to fetch all user conversations');
    }
  }

  async getConversationWithAllMessages(conversationId: string, userId: string = 'admin'): Promise<any> {
    try {
      // Use the existing chat_message endpoint with a special parameter
      const response = await axios.get(`${this.baseURL}/chat_message`, {
        params: {
          action: 'get_conversation_full',
          conversationId: conversationId,
          userId: userId
        }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching full conversation:', error);
      throw new Error('Failed to fetch full conversation');
    }
  }

  async getConversationDetails(conversationId: string, userId: string = 'admin'): Promise<any> {
    try {
      const response = await axios.get(`${this.baseURL}/get_conversation_details`, {
        params: {
          conversationId: conversationId,
          userId: userId
        }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching conversation details:', error);
      throw new Error('Failed to fetch conversation details');
    }
  }

  async deleteConversation(conversationId: string): Promise<void> {
    try {
      await axios.delete(`${this.baseURL}/chat_delete_conversation?conversation_id=${conversationId}`);
    } catch (error) {
      console.error('Error deleting conversation:', error);
      throw new Error('Failed to delete conversation');
    }
  }

  async deleteConversationsByTime(timeValue: number, timePeriod: 'day' | 'week' | 'month' | 'year'): Promise<{ 
    message: string; 
    deletedCount: number;
    checkedCount?: number;
    cutoffTime?: string;
    currentTime?: string;
    debugInfo?: Array<{
      id: string;
      userId: string;
      lastActivity: string;
      ageDays: number;
      willDelete: boolean;
    }>;
  }> {
    try {
      const response = await axios.delete(`${this.baseURL}/delete_conversations_by_time`, {
        data: {
          timeValue,
          timePeriod
        }
      });
      return response.data;
    } catch (error) {
      console.error('Error deleting conversations by time:', error);
      throw new Error('Failed to delete conversations by time');
    }
  }

  async deleteAllConversations(): Promise<{ message: string; deletedCount: number }> {
    try {
      const response = await axios.delete(`${this.baseURL}/delete_all_conversations`);
      return response.data;
    } catch (error) {
      console.error('Error deleting all conversations:', error);
      throw new Error('Failed to delete all conversations');
    }
  }

  async debugConversationTimestamps(): Promise<any> {
    try {
      const response = await axios.get(`${this.baseURL}/debug_conversation_timestamps`);
      return response.data;
    } catch (error) {
      console.error('Error fetching debug timestamps:', error);
      throw new Error('Failed to fetch debug timestamps');
    }
  }

  async checkHealth(): Promise<boolean> {
    try {
      const response = await axios.get(`${this.baseURL}/health_check`);
      return response.data.status === 'healthy';
    } catch (error) {
      console.error('Health check failed:', error);
      return false;
    }
  }
}

export default new ChatService();
