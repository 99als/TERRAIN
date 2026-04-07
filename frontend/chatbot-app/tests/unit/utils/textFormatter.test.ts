import { parseFormattedText, hasHeaders, hasLinks } from '../../../src/utils/textFormatter';

// Mock React Native modules
jest.mock('react-native', () => ({
  Linking: {
    openURL: jest.fn(),
  },
}));

describe('textFormatter', () => {
  describe('parseFormattedText', () => {
    it('should parse plain text', () => {
      const result = parseFormattedText('Hello world');
      expect(result).toBeDefined();
      expect(Array.isArray(result)).toBe(true);
      expect(result.length).toBeGreaterThan(0);
    });

    it('should parse bold text', () => {
      const result = parseFormattedText('**bold text**');
      expect(result).toBeDefined();
      expect(result.some(segment => segment.isBold)).toBe(true);
    });

    it('should parse italic text', () => {
      const result = parseFormattedText('*italic text*');
      expect(result).toBeDefined();
      expect(result.some(segment => segment.isItalic)).toBe(true);
    });

    it('should parse code text', () => {
      const result = parseFormattedText('`code text`');
      expect(result).toBeDefined();
      expect(result.some(segment => segment.isCode)).toBe(true);
    });

    it('should parse links', () => {
      const result = parseFormattedText('[link text](https://example.com)');
      expect(result).toBeDefined();
      expect(result.some(segment => segment.isLink)).toBe(true);
    });

    it('should parse headers', () => {
      const result = parseFormattedText('# Header 1');
      expect(result).toBeDefined();
      expect(result.some(segment => segment.isHeader)).toBe(true);
    });

    it('should handle empty text', () => {
      const result = parseFormattedText('');
      expect(result).toBeDefined();
      expect(Array.isArray(result)).toBe(true);
    });

    it('should handle multiline text', () => {
      const result = parseFormattedText('Line 1\nLine 2');
      expect(result).toBeDefined();
      expect(Array.isArray(result)).toBe(true);
    });
  });

  describe('hasHeaders', () => {
    it('should detect headers', () => {
      expect(hasHeaders('# Header')).toBe(true);
      expect(hasHeaders('## Header 2')).toBe(true);
      expect(hasHeaders('### Header 3')).toBe(true);
    });

    it('should return false for no headers', () => {
      expect(hasHeaders('Just plain text')).toBe(false);
      expect(hasHeaders('**Bold text**')).toBe(false);
    });

    it('should handle empty text', () => {
      expect(hasHeaders('')).toBe(false);
    });
  });

  describe('hasLinks', () => {
    it('should detect links', () => {
      expect(hasLinks('[link](https://example.com)')).toBe(true);
      expect(hasLinks('Check out [this link](https://google.com)')).toBe(true);
    });

    it('should return false for no links', () => {
      expect(hasLinks('Just plain text')).toBe(false);
      expect(hasLinks('**Bold text**')).toBe(false);
    });

    it('should handle empty text', () => {
      expect(hasLinks('')).toBe(false);
    });
  });

  describe('Text Processing Edge Cases', () => {
    it('should handle special characters', () => {
      const result = parseFormattedText('Text with émojis 🚀 and symbols @#$%');
      expect(result).toBeDefined();
      expect(Array.isArray(result)).toBe(true);
    });

    it('should handle nested formatting', () => {
      const result = parseFormattedText('**Bold *and italic***');
      expect(result).toBeDefined();
      expect(Array.isArray(result)).toBe(true);
    });

    it('should handle malformed markdown', () => {
      const result = parseFormattedText('**unclosed bold');
      expect(result).toBeDefined();
      expect(Array.isArray(result)).toBe(true);
    });

    it('should handle very long text', () => {
      const longText = 'A'.repeat(10000);
      const result = parseFormattedText(longText);
      expect(result).toBeDefined();
      expect(Array.isArray(result)).toBe(true);
    });
  });
});