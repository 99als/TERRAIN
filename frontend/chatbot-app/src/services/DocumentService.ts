// DocumentService.ts - Service for handling document operations
// 
// ARCHITECTURE NOTE FOR TEAM:
// Documents are stored in TWO Firebase services:
//
// 1. FIREBASE STORAGE: Actual file content (PDF, DOCX, TXT binary data)
//    - Provides download URLs for file access
//    - Optimized for large files, CDN delivery
//
// 2. FIRESTORE DATABASE: Document metadata + extracted text
//    - Fast queries: list files, search, filter by user
//    - Powers UI with file info without downloading files
//    - Stores extracted text content for chatbot integration
//
// This service calls Firebase Functions that manage both storage locations.
// Upload = Store file in Storage + metadata in Database
// Delete = Remove from both Storage + Database
// List = Query Database only (fast, no file downloads)

const API_BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL || 'https://us-central1-team89-chatbot-dev.cloudfunctions.net';

export interface Document {
  id: string;
  filename: string;
  content_type: string;
  file_size: number;
  upload_date: string;
  status: 'processing' | 'completed' | 'failed' | 'processed';
  word_count: number;
  character_count: number;
  text_content?: string;
  user_id?: string;
  download_url?: string;
  storage_path?: string;
  is_taught?: boolean;  // Whether chunks have been created for this document
  image_processing_current?: number;  // Current image being processed (during 'processing' status)
  image_processing_total?: number;    // Total number of images to process (during 'processing' status)
  image_analysis_status?: 'pending' | 'analyzing' | 'completed' | 'failed';  // Background image analysis status
  image_analysis_current?: number;  // Current image being analyzed (background)
  image_analysis_total?: number;    // Total images to analyze (background)
}

export interface DocumentStats {
  total_documents: number;
  total_size: number;
  file_types: { [key: string]: number };
  status_counts: {
    processing: number;
    completed: number;
    failed: number;
  };
}

export interface UploadResponse {
  document_id: string;
  filename: string;
  file_size: number;
  word_count: number;
  character_count: number;
  upload_date: string;
  download_url: string;
  status: 'success' | 'partial';  // Overall status
  message: string;
  warnings?: Array<{
    type: 'image_analysis' | 'rag_processing';
    message: string;
    details: string[];
  }>;
  // Detailed status fields
  rag_processing: 'success' | 'failed';
  image_analysis: 'success' | 'partial' | 'failed';
  has_text_content: boolean;
  has_images: boolean;
  image_count: number;
  images_analyzed?: number;
  images_total?: number;
}

class DocumentService {
  private getEndpointUrl(endpoint: string): string {
    const endpointUrls: { [key: string]: string } = {
      'upload_document': 'https://upload-document-da4xn3akua-uc.a.run.app',
      'get_documents': 'https://get-documents-da4xn3akua-uc.a.run.app',
      'delete_document': 'https://delete-document-endpoint-da4xn3akua-uc.a.run.app',
      'reprocess_documents': `${API_BASE_URL}/reprocess_documents`,
    };
    
    return endpointUrls[endpoint] || `${API_BASE_URL}/${endpoint}`;
  }

  // Public method to get endpoint URLs
  getEndpoint(endpoint: string): string {
    return this.getEndpointUrl(endpoint);
  }

  // Public method to get current user ID
  getCurrentUserId(): string {
    // You can implement proper user management here
    // For now, return a default value
    return 'anonymous';
  }

  private async makeRequest(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<Response> {
    const url = this.getEndpointUrl(endpoint);
    
    const defaultOptions: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    };

    const mergedOptions = { ...defaultOptions, ...options };

    return fetch(url, mergedOptions);
  }

  async uploadDocument(
    file: File | { name: string; type: string; content: string },
    userId?: string
  ): Promise<UploadResponse> {
    let fileContent: string;
    let filename: string;
    let contentType: string;
    let fileSize = 0;

    if (file instanceof File) {
      // Handle File object (web)
      filename = file.name;
      contentType = file.type;
      fileSize = file.size;
      
      // Convert file to base64
      const arrayBuffer = await file.arrayBuffer();
      const uint8Array = new Uint8Array(arrayBuffer);
      fileContent = btoa(String.fromCharCode(...uint8Array));
    } else {
      // Handle custom file object (React Native)
      filename = file.name;
      contentType = file.type;
      fileContent = file.content; // Already base64 encoded
      // Estimate file size from base64 content (rough approximation)
      fileSize = Math.round((file.content.length * 3) / 4);
    }

    const payload = {
      filename,
      contentType,
      content: fileContent,
      userId: userId || 'anonymous',
      fileSize,
    };

    const response = await this.makeRequest('upload_document', {
      method: 'POST',
      body: JSON.stringify(payload),
    });

    // Accept both 201 (full success) and 207 (partial success with warnings)
    if (!response.ok && response.status !== 207) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.error || `Upload failed with status ${response.status}`);
    }

    return response.json();
  }

  async getUserDocuments(userId?: string, limit?: number): Promise<Document[]> {
    console.log('DocumentService.getUserDocuments called with:', { userId, limit });
    
    const params = new URLSearchParams();
    if (userId) params.append('userId', userId);
    if (limit) params.append('limit', limit.toString());

    const url = `get_documents?${params.toString()}`;
    console.log('GET documents URL:', this.getEndpointUrl(url));

    const response = await this.makeRequest(url, {
      method: 'GET',
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.error('GET documents error response:', errorData);
      throw new Error(errorData.error || `Failed to fetch documents with status ${response.status}`);
    }

    const data = await response.json();
    console.log('GET documents success - found', data.documents?.length || 0, 'documents');
    
    return data.documents;
  }

  async deleteDocument(documentId: string, userId?: string, userRole?: string): Promise<void> {
    console.log('DocumentService.deleteDocument called with:', { documentId, userId, userRole });
    
    const payload = {
      document_id: documentId,
      userId: userId || 'anonymous',
      userRole: userRole || 'employee',
    };
    
    console.log('DELETE payload:', payload);
    console.log('DELETE URL:', this.getEndpointUrl('delete_document'));

    const response = await this.makeRequest('delete_document', {
      method: 'DELETE',
      body: JSON.stringify(payload),
    });

    console.log('DELETE response status:', response.status);
    console.log('DELETE response ok:', response.ok);

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.error('DELETE error response:', errorData);
      const error: any = new Error(errorData.error || `Delete failed with status ${response.status}`);
      error.response = { data: errorData };
      throw error;
    }
    
    console.log('DELETE successful');
  }

  async getDocumentStats(userId?: string): Promise<DocumentStats> {
    const params = new URLSearchParams();
    if (userId) params.append('userId', userId);

    const response = await this.makeRequest(`get_documents?${params.toString()}`, {
      method: 'GET',
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.error || `Failed to fetch stats with status ${response.status}`);
    }

    const data = await response.json();
    return data.stats;
  }

  // Helper methods for file handling

  /**
   * Convert file to base64 string (for React Native)
   */
  async fileToBase64(fileUri: string): Promise<string> {
    // This would need to be implemented using expo-file-system
    // For now, this is just a placeholder
    throw new Error('fileToBase64 not implemented for this platform');
  }

  /**
   * Validate file type
   */
  isValidFileType(contentType: string): boolean {
    const allowedTypes = [
      'application/pdf',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document', // .docx
      'application/msword', // .doc
      'text/plain' // .txt
    ];
    return allowedTypes.includes(contentType);
  }

  /**
   * Validate file size (max 10MB)
   */
  isValidFileSize(fileSize: number): boolean {
    const maxSize = 10 * 1024 * 1024; // 10MB
    return fileSize <= maxSize;
  }

  /**
   * Format file size for display
   */
  formatFileSize(bytes: number): string {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }
}

export default new DocumentService();
