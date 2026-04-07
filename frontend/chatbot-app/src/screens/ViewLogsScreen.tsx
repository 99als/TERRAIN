import React, { useState, useEffect, useRef, useMemo } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  Alert,
  TextInput,
  Modal,
  ScrollView,
  Pressable,
  Platform,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StackNavigationProp } from '@react-navigation/stack';
import { RootStackParamList } from '../types/navigation';
import { useAuth } from '../services/AuthContext';
import MessageBubble from '../components/MessageBubble';
import { Message } from '../types';
import ChatService from '../services/ChatService';

type ViewLogsScreenNavigationProp = StackNavigationProp<RootStackParamList, 'ViewLogs'>;

interface Props {
  navigation: ViewLogsScreenNavigationProp;
}

interface ChatMessage {
  id: string;
  timestamp: string;
  isUser: boolean;
  text: string;
  responseTime?: number;
}

interface Conversation {
  id: string;
  userId: string;
  startTime: string;
  lastActivity: string;
  messageCount: number;
  status: 'active';
  summary: string; // First user message or topic
  messages: ChatMessage[];
  avgResponseTime: number;
}

type TimePeriod = 'day' | 'week' | 'month' | 'year';

export default function ViewLogsScreen({ navigation }: Props) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedConversation, setSelectedConversation] = useState<Conversation | null>(null);
  const [showConversationModal, setShowConversationModal] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [deleteTimeValue, setDeleteTimeValue] = useState('1');
  const [deleteTimePeriod, setDeleteTimePeriod] = useState<TimePeriod>('week');
  const [isDeleting, setIsDeleting] = useState(false);
  const { user } = useAuth();
  const flatListRef = useRef<FlatList>(null);

  useEffect(() => {
    loadConversations();
  }, []);

  const loadConversations = async () => {
    // Only show refresh indicator if not initial load
    if (conversations.length > 0) {
      setIsRefreshing(true);
    } else {
      setIsLoading(true);
    }

    try {
      // Fetch conversations from all users via API
      const response = await ChatService.getAllUserConversations(50);
      
      const fetchedConversations = response.conversations || [];

      // Convert to the frontend format
      const formattedConversations: Conversation[] = fetchedConversations.map((conv: any) => ({
        id: conv.id,
        userId: conv.userId,
        startTime: conv.startTime,
        lastActivity: conv.lastActivity,
        messageCount: conv.messageCount,
        status: conv.status,
        summary: conv.summary,
        avgResponseTime: conv.avgResponseTime,
        messages: conv.messages.map((msg: any) => ({
          id: msg.id,
          timestamp: msg.timestamp,
          isUser: msg.isUser,
          text: msg.text,
          responseTime: msg.responseTime
        }))
      }));

      setConversations(formattedConversations);
    } catch (error) {
      console.error('❌ Error loading conversations:', error);
      if (error instanceof Error) {
        console.error('❌ Error message:', error.message);
        console.error('❌ Error stack:', error.stack);
      }
      Alert.alert('Error', 'Failed to load conversations. Please try again.');

      // If the API fails, show empty list instead of error
      setConversations([]);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  const filteredConversations = conversations.filter(conv => {
    const matchesSearch = conv.summary.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         conv.userId.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         conv.messages.some(msg => msg.text.toLowerCase().includes(searchQuery.toLowerCase()));
    
    return matchesSearch;
  });

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);

    if (diffMins < 60) {
      return `${diffMins}m ago`;
    } else if (diffHours < 24) {
      return `${diffHours}h ago`;
    } else {
      return `${diffDays}d ago`;
    }
  };

  const formatResponseTime = (time: number) => {
    if (time >= 1000) {
      return `${(time / 1000).toFixed(1)}s`;
    }
    return `${time}ms`;
  };

  const handleConversationPress = async (conversation: Conversation) => {
    try {
      // Fetch full conversation with all messages using the new method
      const fullConversation = await ChatService.getConversationWithAllMessages(conversation.id, conversation.userId);
      
      // Convert to the frontend format
      const formattedConversation: Conversation = {
        id: fullConversation.id,
        userId: fullConversation.userId,
        startTime: fullConversation.startTime,
        lastActivity: fullConversation.lastActivity,
        messageCount: fullConversation.messageCount,
        status: fullConversation.status,
        summary: fullConversation.summary,
        avgResponseTime: fullConversation.avgResponseTime,
        messages: fullConversation.messages.map((msg: any) => ({
          id: msg.id,
          timestamp: msg.timestamp,
          isUser: msg.isUser,
          text: msg.text,
          responseTime: msg.responseTime
        }))
      };
      
      setSelectedConversation(formattedConversation);
      setShowConversationModal(true);
    } catch (error) {
      Alert.alert('Error', 'Failed to load full conversation. Showing available messages.');
      console.error('Error loading full conversation:', error);
      
      // Fallback to showing the conversation with limited messages
      setSelectedConversation(conversation);
      setShowConversationModal(true);
    }
  };

  const handleDeleteByTime = async () => {
    console.log('🗑️ Delete by time button pressed!');
    const timeValue = parseInt(deleteTimeValue);
    
    if (isNaN(timeValue) || timeValue < 1 || timeValue > 100) {
      if (Platform.OS === 'web') {
        alert('Invalid Input: Please enter a number between 1 and 99');
      } else {
        Alert.alert('Invalid Input', 'Please enter a number between 1 and 99');
      }
      return;
    }

    console.log('✅ Validation passed, showing confirmation...');

    const confirmMessage = `Delete conversations older than ${timeValue} ${deleteTimePeriod}${timeValue > 1 ? 's' : ''}?`;
    
    // Use native confirm for web, Alert for mobile
    let confirmed = false;
    if (Platform.OS === 'web') {
      confirmed = window.confirm(confirmMessage);
    } else {
      confirmed = await new Promise<boolean>((resolve) => {
        Alert.alert(
          'Confirm Deletion',
          confirmMessage,
          [
            { text: 'Cancel', style: 'cancel', onPress: () => resolve(false) },
            { text: 'Delete', style: 'destructive', onPress: () => resolve(true) }
          ]
        );
      });
    }

    if (!confirmed) {
      console.log('❌ Deletion cancelled');
      return;
    }

    console.log('✅ Deletion confirmed, proceeding...');
    setIsDeleting(true);
    setShowDeleteModal(false);
    
    try {
      const result = await ChatService.deleteConversationsByTime(timeValue, deleteTimePeriod);
      
      // Log debug info
      console.log('🔍 Delete Result:', result);
      console.log('📊 Checked:', result.checkedCount, 'conversations');
      console.log('🗑️ Deleted:', result.deletedCount, 'conversations');
      console.log('⏰ Cutoff Time:', result.cutoffTime);
      console.log('📋 Debug Info:', result.debugInfo);
      
      const successMessage = `Deleted ${result.deletedCount} conversation${result.deletedCount !== 1 ? 's' : ''}`;
      
      if (Platform.OS === 'web') {
        alert(successMessage);
        loadConversations();
      } else {
        Alert.alert('Success', successMessage, [
          { text: 'OK', onPress: () => loadConversations() }
        ]);
      }
    } catch (error) {
      const errorMessage = 'Failed to delete conversations. Please try again.';
      if (Platform.OS === 'web') {
        alert(errorMessage);
      } else {
        Alert.alert('Error', errorMessage);
      }
      console.error('Error deleting conversations by time:', error);
    } finally {
      setIsDeleting(false);
    }
  };

  const handleDeleteAll = async () => {
    console.log('🗑️ Delete all button pressed!');
    
    const confirmMessage = 'Do you want to delete all conversations?';
    
    // Use native confirm for web, Alert for mobile
    let confirmed = false;
    if (Platform.OS === 'web') {
      confirmed = window.confirm(confirmMessage);
    } else {
      confirmed = await new Promise<boolean>((resolve) => {
        Alert.alert(
          'Confirm Deletion',
          confirmMessage,
          [
            { text: 'Cancel', style: 'cancel', onPress: () => resolve(false) },
            { text: 'Delete All', style: 'destructive', onPress: () => resolve(true) }
          ]
        );
      });
    }

    if (!confirmed) {
      console.log('❌ Deletion cancelled');
      return;
    }

    console.log('✅ Deletion confirmed, proceeding...');
    setIsDeleting(true);
    setShowDeleteModal(false);
    
    try {
      const result = await ChatService.deleteAllConversations();
      const successMessage = `Deleted ${result.deletedCount} conversation${result.deletedCount !== 1 ? 's' : ''}`;
      
      if (Platform.OS === 'web') {
        alert(successMessage);
        loadConversations();
      } else {
        Alert.alert('Success', successMessage, [
          { text: 'OK', onPress: () => loadConversations() }
        ]);
      }
    } catch (error) {
      const errorMessage = 'Failed to delete all conversations. Please try again.';
      if (Platform.OS === 'web') {
        alert(errorMessage);
      } else {
        Alert.alert('Error', errorMessage);
      }
      console.error('Error deleting all conversations:', error);
    } finally {
      setIsDeleting(false);
    }
  };

  const renderConversationItem = ({ item }: { item: Conversation }) => (
    <TouchableOpacity
      style={styles.conversationItem}
      onPress={() => handleConversationPress(item)}
    >
      <View style={styles.conversationHeader}>
        <Text style={styles.timestamp}>{formatTimestamp(item.lastActivity)}</Text>
      </View>
      
      <Text style={[styles.userId, { color: '#007AFF' }]}>{item.userId}</Text>
      <Text style={styles.summary} numberOfLines={2}>{item.summary}</Text>
      
      <View style={styles.conversationStats}>
        <Text style={styles.statText}>{item.messageCount} messages</Text>
        <Text style={styles.statText}>
          Avg response: {item.avgResponseTime > 0 ? formatResponseTime(item.avgResponseTime) : 'N/A'}
        </Text>
      </View>
    </TouchableOpacity>
  );

  const renderMessageItem = (message: ChatMessage, index: number) => {
    // Convert ChatMessage to Message format for MessageBubble
    const formattedMessage: Message = {
      id: message.id,
      text: message.text,
      isUser: message.isUser,
      timestamp: message.timestamp,
    };

    return (
      <View key={message.id} style={styles.messageItem}>
        <MessageBubble message={formattedMessage} />
        {!message.isUser && message.responseTime && (
          <View style={styles.responseTimeContainer}>
            <Text style={styles.responseTime}>
              Response time: {formatResponseTime(message.responseTime)}
            </Text>
          </View>
        )}
      </View>
    );
  };

  const ConversationModal = () => {
    if (!showConversationModal) return null;
    
    return (
      <Modal
        visible={showConversationModal}
        animationType="slide"
        onRequestClose={() => setShowConversationModal(false)}
      >
        <SafeAreaView style={styles.modalContainer}>
          <View style={styles.modalHeader}>
            <TouchableOpacity
              style={styles.closeButton}
              onPress={() => setShowConversationModal(false)}
            >
              <Text style={styles.closeButtonText}>✕</Text>
            </TouchableOpacity>
            <Text style={styles.modalTitle}>
              Conversation: {selectedConversation?.userId}
            </Text>
            <View style={styles.placeholder} />
          </View>
          
          {selectedConversation && (
            <FlatList
              ref={flatListRef}
              style={styles.messagesContainer}
              data={selectedConversation.messages}
              renderItem={({ item, index }) => renderMessageItem(item, index)}
              keyExtractor={(item) => item.id}
              showsVerticalScrollIndicator={false}
              onLayout={() => {
                // Scroll to bottom on initial layout
                if (selectedConversation.messages.length > 0) {
                  setTimeout(() => {
                    flatListRef.current?.scrollToEnd({ animated: false });
                  }, 100);
                }
              }}
            />
          )}
        </SafeAreaView>
      </Modal>
    );
  };

  const deleteModal = useMemo(() => {
    if (!showDeleteModal) return null;
    
    return (
      <Modal
        visible={showDeleteModal}
        animationType="slide"
        transparent={true}
        onRequestClose={() => setShowDeleteModal(false)}
      >
        <Pressable 
          style={styles.deleteModalOverlay}
          onPress={() => setShowDeleteModal(false)}
        >
          <Pressable 
            style={styles.deleteModalContainer}
            onPress={(e) => Platform.OS === 'web' && e.stopPropagation()}
          >
            <View style={styles.deleteModalHeader}>
              <Text style={styles.deleteModalTitle}>Delete Conversations</Text>
              <TouchableOpacity
                style={styles.deleteModalCloseButton}
                onPress={() => setShowDeleteModal(false)}
              >
                <Text style={styles.deleteModalCloseText}>✕</Text>
              </TouchableOpacity>
            </View>

            <ScrollView style={styles.deleteModalContent}>
              {/* Delete by Time Period */}
              <View style={styles.deleteSection}>
                <Text style={styles.deleteSectionTitle}>Delete by Time Period</Text>
                <Text style={styles.deleteSectionSubtitle}>
                  Delete conversations older than:
                </Text>

                <View style={styles.timeInputContainer}>
                  <TextInput
                    style={styles.timeValueInput}
                    value={deleteTimeValue}
                    onChangeText={(text) => {
                      // Only allow numeric digits and max 2 characters
                      const numericOnly = text.replace(/[^0-9]/g, '');
                      setDeleteTimeValue(numericOnly.slice(0, 2));
                    }}
                    keyboardType="number-pad"
                    placeholder=""
                    maxLength={2}
                    autoCorrect={false}
                    autoCapitalize="none"
                  />

                <View style={styles.timePeriodSelector}>
                  <View style={styles.timePeriodRow}>
                    {(['day', 'week'] as TimePeriod[]).map((period) => (
                      <TouchableOpacity
                        key={period}
                        style={[
                          styles.timePeriodButton,
                          deleteTimePeriod === period && styles.timePeriodButtonActive
                        ]}
                        onPress={() => setDeleteTimePeriod(period)}
                      >
                        <Text
                          style={[
                            styles.timePeriodButtonText,
                            deleteTimePeriod === period && styles.timePeriodButtonTextActive
                          ]}
                        >
                          {period}(s)
                        </Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                  <View style={styles.timePeriodRow}>
                    {(['month', 'year'] as TimePeriod[]).map((period) => (
                      <TouchableOpacity
                        key={period}
                        style={[
                          styles.timePeriodButton,
                          deleteTimePeriod === period && styles.timePeriodButtonActive
                        ]}
                        onPress={() => setDeleteTimePeriod(period)}
                      >
                        <Text
                          style={[
                            styles.timePeriodButtonText,
                            deleteTimePeriod === period && styles.timePeriodButtonTextActive
                          ]}
                        >
                          {period}(s)
                        </Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                </View>
              </View>

              <TouchableOpacity
                style={styles.deleteButton}
                onPress={() => {
                  console.log('🔴 Delete old button CLICKED!');
                  handleDeleteByTime();
                }}
              >
                <Text style={styles.deleteButtonText}>Delete Old Conversations</Text>
              </TouchableOpacity>
            </View>

            {/* Delete All */}
            <View style={styles.deleteSection}>
              <Text style={styles.deleteSectionTitle}>Delete All Conversations</Text>
              <Text style={styles.deleteSectionSubtitle}>
                Permanently delete all conversations from all users.
              </Text>

              <TouchableOpacity
                style={[styles.deleteButton, styles.deleteAllButton]}
                onPress={() => {
                  console.log('🔴 Delete all button CLICKED!');
                  handleDeleteAll();
                }}
              >
                <Text style={styles.deleteButtonText}>Delete All Conversations</Text>
              </TouchableOpacity>
            </View>
          </ScrollView>
          </Pressable>
        </Pressable>
      </Modal>
    );
  }, [showDeleteModal, deleteTimeValue, deleteTimePeriod, handleDeleteByTime, handleDeleteAll]);

  return (
    <SafeAreaView style={styles.container}>
      {isLoading || isDeleting ? (
        // Initial loading state or deleting state
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#007AFF" />
          <Text style={styles.loadingText}>
            {isDeleting ? 'Deleting conversations...' : 'Loading conversations...'}
          </Text>
        </View>
      ) : (
        <>
          {/* Search Bar */}
          <View style={styles.searchContainer}>
            <TextInput
              style={styles.searchInput}
              placeholder="Search conversations..."
              value={searchQuery}
              onChangeText={setSearchQuery}
              clearButtonMode="while-editing"
            />
          </View>

          {/* Delete Button */}
          <View style={styles.deleteButtonContainer}>
            <TouchableOpacity
              style={styles.deleteHeaderButton}
              onPress={() => setShowDeleteModal(true)}
            >
              <Text style={styles.deleteHeaderButtonText}>Delete Conversations</Text>
            </TouchableOpacity>
          </View>

          {/* Conversations List */}
          <FlatList
            style={styles.conversationsList}
            data={filteredConversations}
            renderItem={renderConversationItem}
            keyExtractor={(item) => item.id}
            showsVerticalScrollIndicator={false}
            refreshControl={
              <RefreshControl
                refreshing={isRefreshing}
                onRefresh={loadConversations}
                tintColor="#007AFF"
              />
            }
            ListEmptyComponent={
              <View style={styles.emptyState}>
                <Text style={styles.emptyStateText}>No conversations found</Text>
                <Text style={styles.emptyStateSubtext}>
                  {searchQuery 
                    ? `No conversations match "${searchQuery}"`
                    : 'No chat conversations available'
                  }
                </Text>
              </View>
            }
          />
        </>
      )}

      <ConversationModal />
      {deleteModal}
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
  header: {
    paddingVertical: 16,
    paddingHorizontal: 24,
    borderBottomWidth: 1,
    borderBottomColor: '#E5E5EA',
    backgroundColor: '#F8F8F8',
  },
  headerTitle: {
    fontSize: 18,
    color: '#000000',
    fontFamily: 'CourierPrime-Regular',
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#8E8E93',
    marginTop: 4,
    fontFamily: 'CourierPrime-Regular',
  },
  searchContainer: {
    paddingHorizontal: 24,
    paddingTop: 16,
    paddingBottom: 8,
  },
  searchInput: {
    height: 40,
    borderWidth: 1,
    borderColor: '#000000',
    borderRadius: 4,
    paddingHorizontal: 12,
    fontSize: 16,
    backgroundColor: '#FFFFFF',
    fontFamily: 'CourierPrime-Regular',
  },
  deleteButtonContainer: {
    paddingHorizontal: 24,
    paddingBottom: 16,
  },
  deleteHeaderButton: {
    height: 40,
    backgroundColor: '#FFFFFF',
    borderWidth: 1,
    borderColor: '#000000',
    borderRadius: 4,
    justifyContent: 'center',
    alignItems: 'center',
  },
  deleteHeaderButtonText: {
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
    color: '#FF3B30',
  },
  filterContainer: {
    flexDirection: 'row',
    paddingHorizontal: 24,
    paddingBottom: 16,
    gap: 8,
  },
  filterButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 4,
    backgroundColor: '#FFFFFF',
    borderWidth: 1,
    borderColor: '#000000',
  },
  filterButtonActive: {
    backgroundColor: '#007AFF',
    borderColor: '#007AFF',
  },
  filterButtonText: {
    fontSize: 14,
    color: '#000000',
    fontFamily: 'CourierPrime-Regular',
  },
  filterButtonTextActive: {
    color: '#FFFFFF',
  },
  conversationsList: {
    flex: 1,
    paddingHorizontal: 24,
    ...(Platform.OS === 'web' && {
      overflow: 'auto' as any,
      maxHeight: 'calc(100vh - 280px)' as any,
    }),
  },
  conversationItem: {
    backgroundColor: '#FFFFFF',
    borderRadius: 4,
    padding: 16,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: '#000000',
  },
  conversationHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  statusContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statusIcon: {
    fontSize: 16,
    marginRight: 6,
  },
  statusText: {
    fontSize: 12,
    fontFamily: 'CourierPrime-Regular',
  },
  timestamp: {
    fontSize: 12,
    color: '#8E8E93',
    fontFamily: 'CourierPrime-Regular',
  },
  userId: {
    fontSize: 14,
    color: '#666666',
    marginBottom: 4,
    fontFamily: 'CourierPrime-Regular',
  },
  summary: {
    fontSize: 16,
    color: '#000000',
    lineHeight: 22,
    marginBottom: 8,
    fontFamily: 'CourierPrime-Regular',
  },
  conversationStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingTop: 8,
    borderTopWidth: 1,
    borderTopColor: '#000000',
  },
  statText: {
    fontSize: 12,
    color: '#8E8E93',
    fontFamily: 'CourierPrime-Regular',
  },
  // Modal Styles
  modalContainer: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 20,
    paddingVertical: 16,
    backgroundColor: '#FFFFFF',
  },
  closeButton: {
    width: 32,
    height: 32,
    borderRadius: 4,
    backgroundColor: '#FFFFFF',
    justifyContent: 'center',
    alignItems: 'center',
  },
  closeButtonText: {
    fontSize: 18,
    color: '#FF0000',
    fontFamily: 'CourierPrime-Regular',
    fontWeight: 'bold',
  },
  modalTitle: {
    fontSize: 18,
    color: '#000000',
    flex: 1,
    textAlign: 'center',
    fontFamily: 'CourierPrime-Regular',
  },
  placeholder: {
    width: 32,
  },
  messagesContainer: {
    flex: 1,
    paddingVertical: 8,
    ...(Platform.OS === 'web' && {
      overflow: 'auto' as any,
      maxHeight: 'calc(100vh - 100px)' as any,
    }),
  },
  messageItem: {
    marginBottom: 8,
  },
  responseTimeContainer: {
    alignItems: 'flex-start',
    paddingLeft: 16,
    marginTop: 2,
  },
  responseTime: {
    fontSize: 10,
    color: '#8E8E93',
    fontFamily: 'CourierPrime-Regular',
    fontStyle: 'italic',
  },
  emptyState: {
    alignItems: 'center',
    paddingVertical: 48,
  },
  emptyStateText: {
    fontSize: 16,
    color: '#8E8E93',
    marginBottom: 8,
    fontFamily: 'CourierPrime-Regular',
  },
  emptyStateSubtext: {
    fontSize: 14,
    color: '#C7C7CC',
    fontFamily: 'CourierPrime-Regular',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#FFFFFF',
  },
  loadingText: {
    marginTop: 12,
    fontSize: 16,
    color: '#8E8E93',
    fontFamily: 'CourierPrime-Regular',
  },
  // Delete Modal Styles
  deleteModalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  deleteModalContainer: {
    backgroundColor: '#FFFFFF',
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#000000',
    width: '100%',
    maxWidth: 500,
    maxHeight: '80%',
  },
  deleteModalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#000000',
  },
  deleteModalTitle: {
    fontSize: 20,
    fontFamily: 'CourierPrime-Regular',
    color: '#000000',
  },
  deleteModalCloseButton: {
    width: 32,
    height: 32,
    justifyContent: 'center',
    alignItems: 'center',
  },
  deleteModalCloseText: {
    fontSize: 24,
    color: '#000000',
    fontFamily: 'CourierPrime-Bold',
  },
  deleteModalContent: {
    padding: 20,
  },
  deleteSection: {
    marginBottom: 30,
  },
  deleteSectionTitle: {
    fontSize: 18,
    fontFamily: 'CourierPrime-Regular',
    color: '#000000',
    marginBottom: 8,
  },
  deleteSectionSubtitle: {
    fontSize: 14,
    fontFamily: 'CourierPrime-Regular',
    color: '#8E8E93',
    marginBottom: 16,
  },
  timeInputContainer: {
    marginBottom: 16,
  },
  timeValueInput: {
    height: 50,
    borderWidth: 1,
    borderColor: '#000000',
    borderRadius: 4,
    paddingHorizontal: 16,
    fontSize: 18,
    fontFamily: 'CourierPrime-Regular',
    backgroundColor: '#FFFFFF',
    textAlign: 'center',
    marginBottom: 12,
  },
  timePeriodSelector: {
    gap: 8,
  },
  timePeriodRow: {
    flexDirection: 'row',
    gap: 8,
    marginBottom: 8,
  },
  timePeriodButton: {
    flex: 1,
    paddingVertical: 12,
    paddingHorizontal: 8,
    borderWidth: 1,
    borderColor: '#000000',
    borderRadius: 4,
    backgroundColor: '#FFFFFF',
    alignItems: 'center',
  },
  timePeriodButtonActive: {
    backgroundColor: '#FFFFFF',
    borderColor: '#000000',
  },
  timePeriodButtonText: {
    fontSize: 14,
    fontFamily: 'CourierPrime-Regular',
    color: '#000000',
  },
  timePeriodButtonTextActive: {
    color: '#007AFF',
  },
  deleteButton: {
    backgroundColor: '#FFFFFF',
    paddingVertical: 14,
    paddingHorizontal: 20,
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#000000',
    alignItems: 'center',
  },
  deleteAllButton: {
    backgroundColor: '#FFFFFF',
  },
  deleteButtonText: {
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
    color: '#FF3B30',
  },
});
