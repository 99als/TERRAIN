import React from 'react';
import { Text, Linking } from 'react-native';
import ZoomableImage from '../components/ZoomableImage';

export interface TextSegment {
  text: string;
  isBold: boolean;
  isItalic: boolean;
  isBoldItalic: boolean;
  isCode: boolean;
  isStrikethrough: boolean;
  isHeader: boolean;
  headerLevel: number; // 1-6 for H1-H6
  isLink: boolean;
  linkUrl?: string; // URL for links
  isImage: boolean; // NEW: for images
  imageUrl?: string; // NEW: URL for images
  imageAlt?: string; // NEW: alt text for images
}

/**
 * Parses text with Markdown formatting and returns an array of text segments
 * Supports: **bold**, *italic*, ***bold+italic***, `code`, ~~strikethrough~~, # headers, [links](url)
 * @param text - The input text with potential Markdown formatting
 * @returns Array of TextSegment objects
 */
export const parseFormattedText = (text: string): TextSegment[] => {
  const segments: TextSegment[] = [];
  
  // Split text by lines to handle headers properly
  const lines = text.split('\n');
  
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    
    // Check if line is a header
    const headerMatch = line.match(/^(#{1,6})\s+(.+)$/);
    if (headerMatch) {
      const headerLevel = headerMatch[1].length;
      const headerText = headerMatch[2];
      
      segments.push({
        text: headerText,
        isBold: false,
        isItalic: false,
        isBoldItalic: false,
        isCode: false,
        isStrikethrough: false,
        isHeader: true,
        headerLevel: headerLevel,
        isLink: false,
        isImage: false,
      });
      
      // Add newline if not the last line
      if (i < lines.length - 1) {
        segments.push({
          text: '\n',
          isBold: false,
          isItalic: false,
          isBoldItalic: false,
          isCode: false,
          isStrikethrough: false,
          isHeader: false,
          headerLevel: 0,
          isLink: false,
          isImage: false,
        });
      }
      continue;
    }
    
    // Process line for other markdown formatting
    const lineSegments = parseLineFormatting(line);
    segments.push(...lineSegments);
    
    // Add newline if not the last line
    if (i < lines.length - 1) {
      segments.push({
        text: '\n',
        isBold: false,
        isItalic: false,
        isBoldItalic: false,
        isCode: false,
        isStrikethrough: false,
        isHeader: false,
        headerLevel: 0,
        isLink: false,
        isImage: false,
      });
    }
  }

  return segments;
};

/**
 * Parses a single line for markdown formatting (excluding headers)
 */
const parseLineFormatting = (text: string): TextSegment[] => {
  const segments: TextSegment[] = [];
  
  // Combined regex for all markdown patterns
  // Order matters: images first, then links, then bold+italic, bold, italic, code, strikethrough
  const regex = /(!?\[([^\]]+)\]\(([^)]+)\))|(\*\*\*([^*]+)\*\*\*)|(\*\*([^*]+)\*\*)|(\*([^*]+)\*)|(_([^_]+)_)|(`([^`]+)`)|(\~\~([^~]+)\~\~)/g;
  
  let lastIndex = 0;
  let match;

  while ((match = regex.exec(text)) !== null) {
    // Add text before the formatted section
    if (match.index > lastIndex) {
      const beforeText = text.slice(lastIndex, match.index);
      if (beforeText) {
        segments.push({
          text: beforeText,
          isBold: false,
          isItalic: false,
          isBoldItalic: false,
          isCode: false,
          isStrikethrough: false,
          isHeader: false,
          headerLevel: 0,
          isLink: false,
          isImage: false,
        });
      }
    }

    // Determine the type of formatting and extract the text
    let formattedText = '';
    let segmentType: Partial<TextSegment> = {
      isBold: false,
      isItalic: false,
      isBoldItalic: false,
      isCode: false,
      isStrikethrough: false,
      isHeader: false,
      headerLevel: 0,
      isLink: false,
      isImage: false,
    };

    if (match[1]) {
      // ![alt](URL) or [link text](URL)
      const fullMatch = match[1];
      if (fullMatch.startsWith('!')) {
        // It's an image: ![alt](URL)
        formattedText = match[2]; // alt text
        segmentType.isImage = true;
        segmentType.imageUrl = match[3];
        segmentType.imageAlt = match[2];
      } else {
        // It's a link: [link text](URL)
        formattedText = match[2];
        segmentType.isLink = true;
        segmentType.linkUrl = match[3];
      }
    } else if (match[4]) {
      // ***bold+italic***
      formattedText = match[5];
      segmentType.isBoldItalic = true;
    } else if (match[6]) {
      // **bold**
      formattedText = match[7];
      segmentType.isBold = true;
    } else if (match[8]) {
      // *italic*
      formattedText = match[9];
      segmentType.isItalic = true;
    } else if (match[10]) {
      // _italic_
      formattedText = match[11];
      segmentType.isItalic = true;
    } else if (match[12]) {
      // `code`
      formattedText = match[13];
      segmentType.isCode = true;
    } else if (match[14]) {
      // ~~strikethrough~~
      formattedText = match[15];
      segmentType.isStrikethrough = true;
    }

    segments.push({
      text: formattedText,
      ...segmentType
    } as TextSegment);

    lastIndex = regex.lastIndex;
  }

  // Add remaining text after the last match
  if (lastIndex < text.length) {
    const remainingText = text.slice(lastIndex);
    if (remainingText) {
      segments.push({
        text: remainingText,
        isBold: false,
        isItalic: false,
        isBoldItalic: false,
        isCode: false,
        isStrikethrough: false,
        isHeader: false,
        headerLevel: 0,
        isLink: false,
        isImage: false,
      });
    }
  }

  // If no matches were found, return the original text as a single segment
  if (segments.length === 0) {
    segments.push({
      text,
      isBold: false,
      isItalic: false,
      isBoldItalic: false,
      isCode: false,
      isStrikethrough: false,
      isHeader: false,
      headerLevel: 0,
      isLink: false,
      isImage: false,
    });
  }

  return segments;
};

/**
 * Renders formatted text with Markdown styling for React Native
 * @param text - The input text with potential Markdown formatting
 * @param normalStyle - Style for normal text
 * @param boldStyle - Style for bold text
 * @param italicStyle - Style for italic text
 * @param boldItalicStyle - Style for bold+italic text
 * @param codeStyle - Style for code text
 * @param strikethroughStyle - Style for strikethrough text
 * @param headerStyles - Array of styles for headers [H1, H2, H3, H4, H5, H6]
 * @param linkStyle - Style for links
 * @returns Array of React Native Text components
 */
export const renderFormattedText = (
  text: string,
  normalStyle: any,
  boldStyle: any,
  italicStyle?: any,
  boldItalicStyle?: any,
  codeStyle?: any,
  strikethroughStyle?: any,
  headerStyles?: any[],
  linkStyle?: any
): React.ReactNode[] => {
  const segments = parseFormattedText(text);
  
  return segments.map((segment, index) => {
    let style = normalStyle;
    let onPress: (() => void) | undefined = undefined;
    
    // NEW: Handle images
    if (segment.isImage && segment.imageUrl) {
      return React.createElement(ZoomableImage, {
        key: index,
        imageUrl: segment.imageUrl,
        imageAlt: segment.imageAlt,
        normalStyle: normalStyle,
      });
    }
    
    if (segment.isLink) {
      style = linkStyle ? [normalStyle, linkStyle] : [normalStyle, { color: '#007AFF', textDecorationLine: 'underline' }];
      onPress = () => {
        if (segment.linkUrl) {
          Linking.openURL(segment.linkUrl).catch((err) => console.error('Failed to open URL:', err));
        }
      };
    } else if (segment.isHeader && headerStyles && headerStyles[segment.headerLevel - 1]) {
      style = [normalStyle, headerStyles[segment.headerLevel - 1]];
    } else if (segment.isBoldItalic && boldItalicStyle) {
      style = [normalStyle, boldItalicStyle];
    } else if (segment.isBold) {
      style = [normalStyle, boldStyle];
    } else if (segment.isItalic && italicStyle) {
      style = [normalStyle, italicStyle];
    } else if (segment.isCode && codeStyle) {
      style = [normalStyle, codeStyle];
    } else if (segment.isStrikethrough && strikethroughStyle) {
      style = [normalStyle, strikethroughStyle];
    }
    
    return React.createElement(Text, {
      key: index,
      style: style,
      onPress: onPress
    }, segment.text);
  });
};

/**
 * Helper function to create default header styles
 * @param baseStyle - Base text style to inherit from
 * @returns Array of header styles [H1, H2, H3, H4, H5, H6]
 */
export const createDefaultHeaderStyles = (baseStyle: any = {}) => {
  return [
    { ...baseStyle, fontSize: (baseStyle.fontSize || 16) * 2, fontWeight: 'bold' }, // H1
    { ...baseStyle, fontSize: (baseStyle.fontSize || 16) * 1.5, fontWeight: 'bold' }, // H2
    { ...baseStyle, fontSize: (baseStyle.fontSize || 16) * 1.25, fontWeight: 'bold' }, // H3
    { ...baseStyle, fontSize: (baseStyle.fontSize || 16) * 1.1, fontWeight: 'bold' }, // H4
    { ...baseStyle, fontSize: baseStyle.fontSize || 16, fontWeight: 'bold' }, // H5
    { ...baseStyle, fontSize: (baseStyle.fontSize || 16) * 0.9, fontWeight: 'bold' }, // H6
  ];
};

/**
 * Helper function to check if text contains headers
 * @param text - The input text to check
 * @returns boolean indicating if headers are present
 */
export const hasHeaders = (text: string): boolean => {
  return /^#{1,6}\s+.+$/m.test(text);
};

/**
 * Helper function to check if text contains links
 * @param text - The input text to check
 * @returns boolean indicating if links are present
 */
export const hasLinks = (text: string): boolean => {
  return /\[[^\]]+\]\([^)]+\)/.test(text);
};
