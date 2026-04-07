import DocumentService from '../../../src/services/DocumentService';

// Mock global fetch
global.fetch = jest.fn();

// Add TextEncoder for Node.js environment
if (typeof global.TextEncoder === 'undefined') {
  global.TextEncoder = require('util').TextEncoder;
}

// Mock File constructor for Node.js environment
global.File = class MockFile {
  content: string;
  name: string;
  type: string;
  size: number;

  constructor(content: string[], name: string, options: { type: string }) {
    this.content = content.join('');
    this.name = name;
    this.type = options.type;
    this.size = this.content.length;
  }

  async arrayBuffer() {
    const encoder = new TextEncoder();
    return encoder.encode(this.content).buffer;
  }
} as any;

describe('DocumentService', () => {
  let mockFetch: jest.MockedFunction<typeof fetch>;

  beforeEach(() => {
    mockFetch = global.fetch as jest.MockedFunction<typeof fetch>;
    mockFetch.mockClear();
  });

  describe('uploadDocument', () => {
    it('should upload document successfully', async () => {
      const mockFile = new File(['test content'], 'test.txt', { type: 'text/plain' });
      const mockResponse = { 
        message: 'Upload successful',
        document_id: 'doc-123',
        filename: 'test.txt',
        file_size: 12,
        word_count: 2,
        character_count: 12,
        upload_date: '2024-01-01T00:00:00Z',
        download_url: 'https://example.com/test.txt'
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockResponse,
      } as Response);

      const result = await DocumentService.uploadDocument(mockFile);

      expect(mockFetch).toHaveBeenCalledTimes(1);
      expect(result).toEqual(mockResponse);
    });

    it('should handle upload error', async () => {
      const mockFile = new File(['test content'], 'test.txt', { type: 'text/plain' });

      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: async () => ({ error: 'Upload failed' }),
      } as Response);

      await expect(DocumentService.uploadDocument(mockFile)).rejects.toThrow('Upload failed');
    });
  });

  describe('getUserDocuments', () => {
    it('should get documents successfully', async () => {
      const mockDocuments = [
        {
          id: 'doc-1',
          filename: 'test.txt',
          content_type: 'text/plain',
          file_size: 100,
          upload_date: '2024-01-01',
          status: 'completed' as const,
          word_count: 10,
          character_count: 100
        }
      ];

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ documents: mockDocuments }),
      } as Response);

      const result = await DocumentService.getUserDocuments('user-123');

      expect(mockFetch).toHaveBeenCalledTimes(1);
      expect(result).toEqual(mockDocuments);
    });

    it('should handle get documents error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 500,
        json: async () => ({ error: 'Server error' }),
      } as Response);

      await expect(DocumentService.getUserDocuments('user-123')).rejects.toThrow('Server error');
    });
  });

  describe('deleteDocument', () => {
    it('should delete document successfully', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ success: true }),
      } as Response);

      await expect(DocumentService.deleteDocument('doc-123')).resolves.not.toThrow();
      expect(mockFetch).toHaveBeenCalledTimes(1);
    });

    it('should handle delete error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 404,
        json: async () => ({ error: 'Document not found' }),
      } as Response);

      await expect(DocumentService.deleteDocument('doc-123')).rejects.toThrow('Document not found');
    });
  });

  describe('File Validation Helpers', () => {
    it('should validate file types correctly', () => {
      expect(DocumentService.isValidFileType('application/pdf')).toBe(true);
      expect(DocumentService.isValidFileType('text/plain')).toBe(true);
      expect(DocumentService.isValidFileType('application/vnd.openxmlformats-officedocument.wordprocessingml.document')).toBe(true);
      expect(DocumentService.isValidFileType('image/jpeg')).toBe(false);
      expect(DocumentService.isValidFileType('video/mp4')).toBe(false);
    });

    it('should validate file sizes correctly', () => {
      const smallSize = 1024; // 1KB
      const largeSize = 15 * 1024 * 1024; // 15MB (over 10MB limit)
      const validSize = 5 * 1024 * 1024; // 5MB

      expect(DocumentService.isValidFileSize(smallSize)).toBe(true);
      expect(DocumentService.isValidFileSize(validSize)).toBe(true);
      expect(DocumentService.isValidFileSize(largeSize)).toBe(false);
    });

    it('should format file sizes correctly', () => {
      expect(DocumentService.formatFileSize(0)).toBe('0 Bytes');
      expect(DocumentService.formatFileSize(1024)).toBe('1 KB');
      expect(DocumentService.formatFileSize(1048576)).toBe('1 MB');
      expect(DocumentService.formatFileSize(1073741824)).toBe('1 GB');
    });
  });

  describe('Service Configuration', () => {
    it('should handle empty file list', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ documents: [] }),
      } as Response);

      const result = await DocumentService.getUserDocuments('user-123');
      expect(result).toEqual([]);
    });

    it('should have required methods', () => {
      // Test that service exists and has expected methods
      expect(typeof DocumentService.uploadDocument).toBe('function');
      expect(typeof DocumentService.getUserDocuments).toBe('function');
      expect(typeof DocumentService.deleteDocument).toBe('function');
      expect(typeof DocumentService.isValidFileType).toBe('function');
      expect(typeof DocumentService.isValidFileSize).toBe('function');
      expect(typeof DocumentService.formatFileSize).toBe('function');
    });

    it('should handle edge cases in helpers', () => {
      // Test edge cases for helper functions
      expect(DocumentService.formatFileSize(0)).toBe('0 Bytes');
      expect(DocumentService.isValidFileSize(0)).toBe(true);
      expect(DocumentService.isValidFileType('')).toBe(false);
    });
  });
});

describe('DocumentService', () => {
  let mockFetch: jest.MockedFunction<typeof fetch>;

  beforeEach(() => {
    mockFetch = global.fetch as jest.MockedFunction<typeof fetch>;
    mockFetch.mockClear();
  });

  describe('uploadDocument', () => {
    it('should upload document successfully', async () => {
      const mockFile = new File(['test content'], 'test.txt', { type: 'text/plain' });
      const mockResponse = { 
        message: 'Upload successful',
        document_id: 'doc-123',
        filename: 'test.txt',
        file_size: 12,
        word_count: 2,
        character_count: 12,
        upload_date: '2024-01-01T00:00:00Z',
        download_url: 'https://example.com/test.txt'
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockResponse,
      } as Response);

      const result = await DocumentService.uploadDocument(mockFile);

      expect(mockFetch).toHaveBeenCalledTimes(1);
      expect(result).toEqual(mockResponse);
    });

    it('should handle upload error', async () => {
      const mockFile = new File(['test content'], 'test.txt', { type: 'text/plain' });

      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: async () => ({ error: 'Upload failed' }),
      } as Response);

      await expect(DocumentService.uploadDocument(mockFile)).rejects.toThrow('Upload failed');
    });
  });

  describe('getUserDocuments', () => {
    it('should get documents successfully', async () => {
      const mockDocuments = [
        {
          id: 'doc-1',
          filename: 'test.txt',
          content_type: 'text/plain',
          file_size: 100,
          upload_date: '2024-01-01',
          status: 'completed' as const,
          word_count: 10,
          character_count: 100
        }
      ];

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ documents: mockDocuments }),
      } as Response);

      const result = await DocumentService.getUserDocuments('user-123');

      expect(mockFetch).toHaveBeenCalledTimes(1);
      expect(result).toEqual(mockDocuments);
    });

    it('should handle get documents error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 500,
        json: async () => ({ error: 'Server error' }),
      } as Response);

      await expect(DocumentService.getUserDocuments('user-123')).rejects.toThrow('Server error');
    });
  });

  describe('deleteDocument', () => {
    it('should delete document successfully', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ success: true }),
      } as Response);

      await expect(DocumentService.deleteDocument('doc-123')).resolves.not.toThrow();
      expect(mockFetch).toHaveBeenCalledTimes(1);
    });

    it('should handle delete error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 404,
        json: async () => ({ error: 'Document not found' }),
      } as Response);

      await expect(DocumentService.deleteDocument('doc-123')).rejects.toThrow('Document not found');
    });
  });

  describe('File Validation Helpers', () => {
    it('should validate file types correctly', () => {
      expect(DocumentService.isValidFileType('application/pdf')).toBe(true);
      expect(DocumentService.isValidFileType('text/plain')).toBe(true);
      expect(DocumentService.isValidFileType('application/vnd.openxmlformats-officedocument.wordprocessingml.document')).toBe(true);
      expect(DocumentService.isValidFileType('image/jpeg')).toBe(false);
      expect(DocumentService.isValidFileType('video/mp4')).toBe(false);
    });

    it('should validate file sizes correctly', () => {
      const smallSize = 1024; // 1KB
      const largeSize = 15 * 1024 * 1024; // 15MB (over 10MB limit)
      const validSize = 5 * 1024 * 1024; // 5MB

      expect(DocumentService.isValidFileSize(smallSize)).toBe(true);
      expect(DocumentService.isValidFileSize(validSize)).toBe(true);
      expect(DocumentService.isValidFileSize(largeSize)).toBe(false);
    });

    it('should format file sizes correctly', () => {
      expect(DocumentService.formatFileSize(0)).toBe('0 Bytes');
      expect(DocumentService.formatFileSize(1024)).toBe('1 KB');
      expect(DocumentService.formatFileSize(1048576)).toBe('1 MB');
      expect(DocumentService.formatFileSize(1073741824)).toBe('1 GB');
    });
  });

  describe('Service Configuration', () => {
    it('should handle empty file list', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ documents: [] }),
      } as Response);

      const result = await DocumentService.getUserDocuments('user-123');
      expect(result).toEqual([]);
    });

    it('should handle basic functionality', () => {
      // Test that service exists and has expected methods
      expect(typeof DocumentService.uploadDocument).toBe('function');
      expect(typeof DocumentService.getUserDocuments).toBe('function');
      expect(typeof DocumentService.deleteDocument).toBe('function');
      expect(typeof DocumentService.isValidFileType).toBe('function');
      expect(typeof DocumentService.isValidFileSize).toBe('function');
      expect(typeof DocumentService.formatFileSize).toBe('function');
    });

    it('should handle edge cases', () => {
      // Test edge cases for helper functions
      expect(DocumentService.formatFileSize(0)).toBe('0 Bytes');
      expect(DocumentService.isValidFileSize(0)).toBe(true);
      expect(DocumentService.isValidFileType('')).toBe(false);
    });
  });
});