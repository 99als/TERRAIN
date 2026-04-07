import React, { useState } from 'react';
import { View, Text, StyleSheet, Platform } from 'react-native';
import { Message } from '../types';
import { renderFormattedText, createDefaultHeaderStyles } from '../utils/textFormatter';

interface MessageBubbleProps {
  message: Message;
}

const formatResponseTime = (time: number) => {
  if (time >= 1000) {
    return `${(time / 1000).toFixed(1)}s`;
  }
  return `${time}ms`;
};

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  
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
      <View>
        {renderFormattedText(
          message.text,
          messageTextStyle,
          styles.boldText,
          styles.italicText,
          styles.boldItalicText,
          styles.codeText,
          styles.strikethroughText,
          headerStyles,
          styles.linkText
        )}
      </View>
      
      <Text style={styles.timestamp}>
        {new Date(message.timestamp).toLocaleTimeString([], { 
          hour: '2-digit', 
          minute: '2-digit' 
        })}
        {!message.isUser && message.responseTime && (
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
  // NEW: Image display styles
  imagesContainer: {
    marginTop: 12,
    gap: 8,
  },
  imagesHeader: {
    fontSize: 13,
    fontFamily: 'CourierPrime-Bold',
    color: '#666',
    marginBottom: 4,
  },
  imageContainer: {
    marginTop: 8,
    borderRadius: 8,
    overflow: 'hidden',
    backgroundColor: '#f5f5f5',
    position: 'relative',
  },
  image: {
    width: '100%',
    height: 200,
    backgroundColor: '#f5f5f5',
  },
  imageLoadingOverlay: {
    position: 'absolute' as const,
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: 'rgba(255, 255, 255, 0.8)',
    zIndex: 1,
  },
  imageCaption: {
    fontSize: 11,
    fontFamily: 'CourierPrime-Regular',
    color: '#666',
    padding: 8,
    backgroundColor: '#f9f9f9',
  },
  imageError: {
    padding: 16,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#ffe6e6',
    minHeight: 80,
  },
  imageErrorText: {
    fontSize: 12,
    fontFamily: 'CourierPrime-Regular',
    color: '#d32f2f',
    textAlign: 'center',
  },
});

export default MessageBubble;
