import React, { useState, useEffect, useRef } from 'react';
import { 
  StyleSheet, 
  Text, 
  View, 
  FlatList, 
  Alert,
  ActivityIndicator,
  Platform,
  KeyboardAvoidingView
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StackNavigationProp } from '@react-navigation/stack';
import MessageBubble from '../components/MessageBubble';
import TypingMessage from '../components/TypingMessage';
import ChatInput from '../components/ChatInput';
import ChatService from '../services/ChatService';
import { Message } from '../types';
import { RootStackParamList } from '../types/navigation';
import { useAuth } from '../services/AuthContext';

type ChatbotScreenNavigationProp = StackNavigationProp<RootStackParamList, 'Chatbot'>;

interface Props {
  navigation: ChatbotScreenNavigationProp;
}

export default function ChatbotScreen({ navigation }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(true);
  const [isTyping, setIsTyping] = useState(false);
  const { user } = useAuth();
  const flatListRef = useRef<FlatList>(null);
  const healthCheckIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const skipTypingRef = useRef<(() => void) | null>(null);
  const lastMessageIdRef = useRef<string | null>(null);

  useEffect(() => {
    checkConnection();
    addWelcomeMessage();

    // Cleanup on unmount
    return () => {
      if (healthCheckIntervalRef.current) {
        clearInterval(healthCheckIntervalRef.current);
      }
    };
  }, []);

  const checkConnection = async () => {
    setIsConnecting(true);
    try {
      const healthy = await ChatService.checkHealth();
      setIsConnected(healthy);
      
      if (healthy) {
        // Connected successfully - start continuous health monitoring every 30 seconds
        if (healthCheckIntervalRef.current) {
          clearInterval(healthCheckIntervalRef.current);
        }
        healthCheckIntervalRef.current = setInterval(() => {
          checkConnection();
        }, 30000); // Check every 30 seconds when online (light monitoring)
      } else {
        // Not connected - show alert on first attempt only
        if (!healthCheckIntervalRef.current) {
          Alert.alert(
            'Connection Issue', 
            'Unable to connect to the chat server. Retrying automatically...'
          );
        }
        // Retry more frequently when offline - every 5 seconds
        if (!healthCheckIntervalRef.current) {
          healthCheckIntervalRef.current = setInterval(() => {
            checkConnection();
          }, 5000); // Check every 5 seconds when offline (fast reconnection)
        }
      }
    } catch (error) {
      setIsConnected(false);
      // Start retry interval if not already running - every 5 seconds
      if (!healthCheckIntervalRef.current) {
        healthCheckIntervalRef.current = setInterval(() => {
          checkConnection();
        }, 5000); // Check every 5 seconds when offline (fast reconnection)
      }
    } finally {
      setIsConnecting(false);
    }
  };

  const addWelcomeMessage = () => {
    const userName = user?.name || 'there';
    const welcomeMessage: Message = {
      id: '1',
      text: `Hello ${userName}! I am the TERRAIN chatbot. How can I help you today?`,
      isUser: false,
      timestamp: new Date().toISOString(),
      // No responseTime for welcome message since it's not a real API response
    };
    setMessages([welcomeMessage]);
    // Mark welcome message as already processed so it doesn't trigger typing
    lastMessageIdRef.current = '1';
  };

  const handleSendMessage = async (messageText: string) => {
    // Record the start time for response time calculation
    const startTime = Date.now();
    
    // Add user message immediately
    const userMessage: Message = {
      id: Date.now().toString(),
      text: messageText,
      isUser: true,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    // Auto-scroll to bottom after adding user message
    setTimeout(() => {
      flatListRef.current?.scrollToEnd({ animated: true });
    }, 100);

    try {
      const response = await ChatService.sendMessage(messageText, conversationId, user?.name || 'anonymous');

      // Calculate response time
      const responseTime = Date.now() - startTime;
      
      // Update conversation ID if it's a new conversation
      if (!conversationId && response.conversation_id) {
        setConversationId(response.conversation_id);
      }

      // Add bot response
      const botMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: response.response,
        isUser: false,
        timestamp: response.timestamp,
        conversationId: response.conversation_id,
        responseTime: responseTime,
        imageReferences: response.image_references || [],
      };

      setMessages(prev => [...prev, botMessage]);
      // This will be the new message that should trigger typing
      lastMessageIdRef.current = null; // Reset so the new message triggers typing
      
      // Auto-scroll to bottom after bot response
      setTimeout(() => {
        flatListRef.current?.scrollToEnd({ animated: true });
      }, 100);
    } catch (error) {
      Alert.alert('Error', 'Failed to send message. Please try again.');
      console.error('Send message error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSkipTyping = () => {
    if (skipTypingRef.current) {
      skipTypingRef.current();
    }
  };

    const renderMessage = ({ item }: { item: Message }) => {
    // Only trigger typing for the last bot message if it hasn't been processed yet
    const isLastMessage = messages[messages.length - 1]?.id === item.id;
    const isNewBotMessage = !item.isUser && isLastMessage && lastMessageIdRef.current !== item.id;
    
    return (
      <TypingMessage 
        message={item} 
        onTypingStart={() => {
          if (isNewBotMessage) {
            setIsTyping(true);
          }
        }}
        onTypingComplete={() => {
          if (isNewBotMessage) {
            setIsTyping(false);
            skipTypingRef.current = null;
            lastMessageIdRef.current = item.id;
          }
        }}
        onSkipReady={(skipFn: () => void) => {
          if (isNewBotMessage) {
            skipTypingRef.current = skipFn;
          }
        }}
      />
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <KeyboardAvoidingView 
        style={styles.keyboardAvoidingView}
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        keyboardVerticalOffset={Platform.OS === 'ios' ? 120 : 20}
      >
        {/* Header */}
        <View style={styles.header}>
          {isConnecting && (
            <ActivityIndicator 
              size="small" 
              color="#FF9500" 
              style={styles.statusSpinner}
            />
          )}
          {!isConnecting && (
            <Text style={[
              styles.statusText, 
              { color: isConnected ? '#34C759' : '#FF3B30' }
            ]}>
              {isConnected ? 'online' : 'offline'}
            </Text>
          )}
        </View>

        {/* Messages */}
        <FlatList
          ref={flatListRef}
          style={styles.messagesList}
          data={messages}
          renderItem={renderMessage}
          keyExtractor={(item) => item.id}
          showsVerticalScrollIndicator={false}
          keyboardShouldPersistTaps="handled"
          onContentSizeChange={() => {
            // Auto-scroll to bottom when content changes
            flatListRef.current?.scrollToEnd({ animated: true });
          }}
          onLayout={() => {
            // Scroll to bottom on initial layout
            if (messages.length > 0) {
              setTimeout(() => {
                flatListRef.current?.scrollToEnd({ animated: false });
              }, 100);
            }
          }}
        />
        
        {/* Loading indicator */}
        {isLoading ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="small" color="#007AFF" />
            <Text style={styles.loadingText}>Thinking...</Text>
          </View>
        ) : null}

        {/* Chat Input */}
        <ChatInput 
          onSendMessage={handleSendMessage} 
          isLoading={isLoading}
          isTyping={isTyping}
          onSkip={handleSkipTyping}
        />
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
    ...(Platform.OS === 'web' && {
      height: '100vh' as any,
      overflow: 'hidden' as any,
    }),
  },
  keyboardAvoidingView: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 8,
    backgroundColor: 'rgba(255, 255, 255, 0.5)',
  },
  statusText: {
    fontSize: 18,
    fontFamily: 'CourierPrime-Regular',
    fontWeight: '600',
  },
  statusSpinner: {
    marginRight: 8,
  },
  messagesList: {
    flex: 1,
    paddingVertical: 8,
    ...(Platform.OS === 'web' && {
      overflow: 'auto' as any,
      maxHeight: 'calc(100vh - 200px)' as any,
    }),
  },
  loadingContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
  },
  loadingText: {
    marginLeft: 8,
    color: '#8E8E93',
    fontSize: 14,
    fontFamily: 'CourierPrime-Regular',
  },
});
