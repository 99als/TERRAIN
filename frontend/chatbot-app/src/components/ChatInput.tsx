import React, { useState } from 'react';
import { 
  View, 
  TextInput, 
  TouchableOpacity, 
  Text, 
  StyleSheet,
  Alert,
  Platform
} from 'react-native';

interface ChatInputProps {
  onSendMessage: (message: string) => void;
  isLoading?: boolean;
  isTyping?: boolean;
  onSkip?: () => void;
}

const ChatInput: React.FC<ChatInputProps> = ({ 
  onSendMessage, 
  isLoading = false,
  isTyping = false,
  onSkip
}) => {
  const [message, setMessage] = useState('');

  const handleSend = () => {
    if (message.trim() && !isLoading) {
      onSendMessage(message.trim());
      setMessage('');
    }
  };

  const handleSkip = () => {
    if (onSkip) {
      onSkip();
    }
  };

  const handleKeyPress = (e: any) => {
    // Only handle Enter key on web platform
    if (Platform.OS === 'web' && e.nativeEvent.key === 'Enter' && !e.nativeEvent.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <View style={styles.container}>
      <TextInput
        style={styles.textInput}
        value={message}
        onChangeText={setMessage}
        placeholder="Type your message..."
        multiline
        maxLength={1000}
        editable={!isLoading && !isTyping}
        onKeyPress={handleKeyPress}
        blurOnSubmit={false}
      />
      {isTyping ? (
        <TouchableOpacity
          style={styles.skipButton}
          onPress={handleSkip}
          activeOpacity={0.7}
        >
          <Text style={styles.skipButtonText}>{'>>>'}</Text>
        </TouchableOpacity>
      ) : (
        <TouchableOpacity
          style={[
            styles.sendButton,
            (!message.trim() || isLoading) && styles.sendButtonDisabled,
            { pointerEvents: (!message.trim() || isLoading) ? 'none' : 'auto' }
          ]}
          onPress={handleSend}
          disabled={!message.trim() || isLoading}
          activeOpacity={0.7}
        >
          <Text style={[
            styles.sendButtonText,
            (!message.trim() || isLoading) && styles.sendButtonTextDisabled
          ]}>
            {isLoading ? '...' : 'Send'}
          </Text>
        </TouchableOpacity>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#FFFFFF',
  },
  textInput: {
    flex: 1,
    maxHeight: 100,
    height: 40,
    paddingHorizontal: 16,
    paddingVertical: 10,
    backgroundColor: '#FFFFFF',
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#000000',
    fontSize: 16,
    marginRight: 12,
    fontFamily: 'CourierPrime-Regular',
    ...(Platform.OS === 'web' && {
      outlineStyle: 'none' as any,
      ':focus': {
        borderColor: '#007AFF',
        outlineStyle: 'none',
      } as any,
    }),
  },
  sendButton: {
    backgroundColor: 'transparent',
    borderWidth: 1,
    borderColor: '#000000',
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 4,
    minWidth: 60,
    height: 40,
    alignItems: 'center',
    justifyContent: 'center',
  },
  sendButtonDisabled: {
    backgroundColor: 'transparent',
    borderColor: '#000000',
  },
  sendButtonText: {
    color: '#007AFF',
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
  },
  sendButtonTextDisabled: {
    color: '#8E8E93',
  },
  skipButton: {
    backgroundColor: '#FFFFFF',
    borderWidth: 1,
    borderColor: '#000000',
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 4,
    minWidth: 80,
    height: 40,
    alignItems: 'center',
    justifyContent: 'center',
  },
  skipButtonText: {
    color: '#007AFF',
    fontSize: 16,
    fontFamily: 'CourierPrime-Bold',
    fontWeight: '600',
  },
});

export default ChatInput;
