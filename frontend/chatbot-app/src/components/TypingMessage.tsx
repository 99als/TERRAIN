import React, { useState, useEffect, useRef } from 'react';
import { View, Text, StyleSheet, Platform } from 'react-native';
import { Message } from '../types';
import { renderFormattedText, createDefaultHeaderStyles } from '../utils/textFormatter';

interface TypingMessageProps {
  message: Message;
  onTypingComplete?: () => void;
  onTypingStart?: () => void;
  onSkipReady?: (skipFn: () => void) => void;
  typingSpeed?: number; // milliseconds per character
}

const formatResponseTime = (time: number) => {
  if (time >= 1000) {
    return `${(time / 1000).toFixed(1)}s`;
  }
  return `${time}ms`;
};

const TypingMessage: React.FC<TypingMessageProps> = ({ 
  message, 
  onTypingComplete,
  onTypingStart,
  onSkipReady,
  typingSpeed = 20 // default 20ms per character (faster than ChatGPT's ~30-40ms)
}) => {
  const [displayedText, setDisplayedText] = useState('');
  const [isTypingComplete, setIsTypingComplete] = useState(false);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const currentIndexRef = useRef(0);
  const hasCompletedRef = useRef(false);

  useEffect(() => {
    const fullText = message.text;

    // If already completed, just show full text immediately
    if (hasCompletedRef.current) {
      setDisplayedText(fullText);
      setIsTypingComplete(true);
      return;
    }

    // Calculate dynamic typing speed based on message length
    // Short messages (< 100 chars): 20ms per char
    // Medium messages (100-500 chars): 10ms per char
    // Long messages (> 500 chars): 5ms per char
    const calculateTypingSpeed = (textLength: number): number => {
      if (textLength < 100) return typingSpeed;
      if (textLength < 500) return Math.max(5, typingSpeed / 2);
      return Math.max(3, typingSpeed / 4);
    };

    const dynamicSpeed = calculateTypingSpeed(fullText.length);

    // Notify parent that typing has started
    if (onTypingStart) {
      onTypingStart();
    }

    // Function to skip to the end
    const skipToEnd = () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
      setDisplayedText(fullText);
      setIsTypingComplete(true);
      hasCompletedRef.current = true;
      if (onTypingComplete) {
        onTypingComplete();
      }
    };

    // Provide skip function to parent
    if (onSkipReady) {
      onSkipReady(skipToEnd);
    }

    // Typing animation for all messages (both user and bot)
    intervalRef.current = setInterval(() => {
      if (currentIndexRef.current <= fullText.length) {
        setDisplayedText(fullText.slice(0, currentIndexRef.current));
        currentIndexRef.current++;
      } else {
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
        setIsTypingComplete(true);
        hasCompletedRef.current = true;
        if (onTypingComplete) {
          onTypingComplete();
        }
      }
    }, dynamicSpeed);

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [message.text, typingSpeed, onTypingComplete, onTypingStart, onSkipReady]);

  const messageTextStyle = [
    styles.messageText,
    message.isUser ? styles.userText : styles.botText
  ];
  
  // Create header styles with proper color inheritance
  const baseHeaderStyle = {
    fontFamily: 'CourierPrime-Bold',
    color: message.isUser ? '#007AFF' : '#000000',
  };
  const headerStyles = createDefaultHeaderStyles(baseHeaderStyle);
  
  return (
    <View style={[
      styles.container,
      message.isUser ? styles.userMessage : styles.botMessage
    ]}>
      <Text style={messageTextStyle}>
        {renderFormattedText(
          displayedText,
          messageTextStyle,
          styles.boldText,
          styles.italicText,
          styles.boldItalicText,
          styles.codeText,
          styles.strikethroughText,
          headerStyles,
          styles.linkText
        )}
        {!isTypingComplete && (
          <Text style={[styles.cursor, message.isUser && styles.userCursor]}>▊</Text>
        )}
      </Text>
      <Text style={styles.timestamp}>
        {new Date(message.timestamp).toLocaleTimeString([], { 
          hour: '2-digit', 
          minute: '2-digit' 
        })}
        {!message.isUser && message.responseTime && isTypingComplete && (
          ` • ${formatResponseTime(message.responseTime)}`
        )}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    maxWidth: '80%',
    marginVertical: 4,
    marginHorizontal: 16,
    padding: 12,
    borderRadius: 16,
  },
  userMessage: {
    alignSelf: 'flex-end',
    backgroundColor: 'transparent',
  },
  botMessage: {
    alignSelf: 'flex-start',
    backgroundColor: 'transparent',
  },
  messageText: {
    fontSize: 16,
    lineHeight: 20,
    fontFamily: 'CourierPrime-Regular',
  },
  userText: {
    color: '#007AFF',
  },
  botText: {
    color: '#000000',
  },
  boldText: {
    fontFamily: 'CourierPrime-Bold',
    fontWeight: 'bold',
  },
  italicText: {
    fontFamily: 'CourierPrime-Italic',
    fontStyle: 'italic',
  },
  boldItalicText: {
    fontFamily: 'CourierPrime-BoldItalic',
    fontWeight: 'bold',
    fontStyle: 'italic',
  },
  codeText: {
    fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace',
    backgroundColor: '#f1f3f4',
    paddingHorizontal: 4,
    paddingVertical: 2,
    borderRadius: 3,
    fontSize: 14,
  },
  strikethroughText: {
    textDecorationLine: 'line-through',
  },
  linkText: {
    color: '#007AFF',
    textDecorationLine: 'underline',
  },
  timestamp: {
    fontSize: 12,
    marginTop: 4,
    opacity: 0.7,
    fontFamily: 'CourierPrime-Regular',
  },
  cursor: {
    color: '#000000',
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
  },
  userCursor: {
    color: '#007AFF',
  },
});

export default TypingMessage;
