import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  Alert,
  ScrollView,
  ActivityIndicator,
  Platform,
  Modal,
  Linking,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StackNavigationProp } from '@react-navigation/stack';
import { RootStackParamList } from '../types/navigation';
import * as DocumentPicker from 'expo-document-picker';
import * as FileSystem from 'expo-file-system/legacy';
import DocumentService from '../services/DocumentService';
import { Document as DocType } from '../services/DocumentService';
import { WebView } from 'react-native-webview';
import { useAuth } from '../services/AuthContext';

// Platform-aware alert functions
const showAlert = (title: string, message?: string) => {
  if (Platform.OS === 'web') {
    window.alert(message ? `${title}

${message}` : title);
  } else {
    Alert.alert(title, message);
  }
};

const showConfirm = (
  title: string, 
  message: string, 
  confirmText: string = 'OK',
  cancelText: string = 'Cancel',
  isDestructive: boolean = false
): Promise<boolean> => {
  return new Promise((resolve) => {
    if (Platform.OS === 'web') {
      resolve(window.confirm(`${title}

${message}`));
    } else {
      Alert.alert(
        title,
        message,
        [
          { text: cancelText, style: 'cancel', onPress: () => resolve(false) },
          { text: confirmText, style: isDestructive ? 'destructive' : 'default', onPress: () => resolve(true) }
        ]
      );
    }
  });
};

type UploadDocsScreenNavigationProp = StackNavigationProp<RootStackParamList, 'UploadDocs'>;

interface Props {
  navigation: UploadDocsScreenNavigationProp;
}

interface UploadedFile {
  id: string;
  name: string;
  size: string;
  uploadDate: string;
  status: 'waiting' | 'uploading' | 'completed' | 'failed' | 'processing';
  type?: string;
  downloadUrl?: string;
  is_taught?: boolean;  // Whether chunks have been created for this document
  image_processing_current?: number;  // Current image being processed
  image_processing_total?: number;    // Total number of images to process
  image_analysis_status?: 'pending' | 'analyzing' | 'completed' | 'failed';  // Background image analysis
  image_analysis_current?: number;  // Current image being analyzed (background)
  image_analysis_total?: number;    // Total images to analyze (background)
}

export default function UploadDocsScreen({ navigation }: Props) {
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [viewerVisible, setViewerVisible] = useState(false);
  const { user } = useAuth();
  const [selectedDocument, setSelectedDocument] = useState<DocType | null>(null);
  const [deletingFileId, setDeletingFileId] = useState<string | null>(null);

  // Load existing documents on mount
  useEffect(() => {
    loadExistingDocuments();
  }, []);

  const loadExistingDocuments = async () => {
    try {
      setIsLoading(true);
      const documents = await DocumentService.getUserDocuments();
      const formattedFiles: UploadedFile[] = documents.map((doc: DocType) => {
        // Simplify status - just check if completed or failed
        const isCompleted = (doc.status === 'processed' || doc.status === 'completed');
        
        return {
          id: doc.id,
          name: doc.filename,
          size: DocumentService.formatFileSize(doc.file_size),
          uploadDate: new Date(doc.upload_date).toLocaleDateString(),
          status: doc.status === 'failed' ? 'failed' : 
                  isCompleted ? 'completed' : 'processing',
          type: doc.content_type,
          downloadUrl: doc.download_url,
          is_taught: true  // Always true for completed documents
        };
      });
      
      // Preserve temporary files (waiting, uploading) and merge with server documents
      setUploadedFiles(prev => {
        // Get all temporary files that are still in progress (have temp- IDs or are waiting/uploading)
        const tempFiles = prev.filter(file => 
          file.id.startsWith('temp-') || 
          (file.status === 'waiting' || file.status === 'uploading')
        );
        
        // Combine temp files with server documents, ensuring no duplicates by ID
        const serverDocIds = new Set(formattedFiles.map(f => f.id));
        const filteredTempFiles = tempFiles.filter(f => !serverDocIds.has(f.id));
        
        return [...filteredTempFiles, ...formattedFiles];
      });
    } catch (error) {
      console.error('Error loading documents:', error);
      showAlert('Error', 'Failed to load documents');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFileUpload = async () => {
    try {
      setIsUploading(true);
      
      const result = await DocumentPicker.getDocumentAsync({
        type: ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword', 'text/plain'],
        copyToCacheDirectory: true,
        multiple: true, // Enable multiple file selection
      });

      if (result.canceled) {
        return;
      }

      // Handle multiple files
      const files = result.assets || [result as any];
      const maxFileSize = 100 * 1024 * 1024; // 100MB in bytes
      const validFiles: any[] = [];
      
      // First, validate all files and create temporary entries
      for (const file of files) {
        // Check file size limit
        if (file.size && file.size > maxFileSize) {
          const fileSizeInMB = (file.size / (1024 * 1024)).toFixed(2);
          const maxSizeInMB = (maxFileSize / (1024 * 1024)).toFixed(0);
          
          showAlert(
            'File Too Large',
            `The file "${file.name}" is ${fileSizeInMB}MB, which exceeds the maximum file size limit of ${maxSizeInMB}MB. Please select a smaller file.`
          );
          continue; // Skip this file
        }
        
        validFiles.push(file);
      }

      if (validFiles.length === 0) {
        return;
      }

      // Create temporary entries for all valid files and show them immediately
      const tempFiles: UploadedFile[] = validFiles.map((file, index) => ({
        id: `temp-${Date.now()}-${index}`,
        name: file.name,
        size: DocumentService.formatFileSize(file.size || 0),
        uploadDate: new Date().toLocaleDateString(),
        status: 'waiting' as const,
        type: file.mimeType || undefined,
        is_taught: false
      }));
      
      // Track warnings from uploads
      const uploadWarnings: Array<{ filename: string; warnings: any[] }> = [];
      
      // Add all files to the UI immediately
      setUploadedFiles(prev => [...tempFiles, ...prev]);

      // Process files one by one
      for (let i = 0; i < validFiles.length; i++) {
        const file = validFiles[i];
        const tempFile = tempFiles[i];
        
        try {
          // Update status to uploading
          setUploadedFiles(prev => 
            prev.map(f => 
              f.id === tempFile.id 
                ? { ...f, status: 'uploading' as const }
                : f
            )
          );

          // Convert file to base64 for upload
          let base64Content: string;
          
          if (Platform.OS === 'web') {
            // For web platform, we need to handle the file differently
            // Create a File object from the picker result if needed
            try {
              if (file.uri.startsWith('blob:') || file.uri.startsWith('data:')) {
                // Handle blob or data URL
                const response = await fetch(file.uri);
                const blob = await response.blob();
                
                // Convert blob to base64 more efficiently
                const reader = new FileReader();
                base64Content = await new Promise<string>((resolve, reject) => {
                  reader.onload = () => {
                    const result = reader.result as string;
                    // Remove the data URL prefix (e.g., "data:application/pdf;base64,")
                    const base64 = result.split(',')[1];
                    resolve(base64);
                  };
                  reader.onerror = reject;
                  reader.readAsDataURL(blob);
                });
              } else {
                // Try to read the file directly using FileSystem (works on web too)
                base64Content = await FileSystem.readAsStringAsync(file.uri, {
                  encoding: 'base64' as any,
                });
              }
            } catch (error) {
              console.error('File reading error:', error);
              throw new Error('Failed to read file content');
            }
          } else {
            // For React Native, read file using FileSystem
            base64Content = await FileSystem.readAsStringAsync(file.uri, {
              encoding: 'base64' as any,
            });
          }

          // Upload to backend
          const response = await DocumentService.uploadDocument(
            {
              name: file.name,
              type: file.mimeType || 'application/octet-stream',
              content: base64Content
            },
            user?.name || 'anonymous'
          );

          // Check for warnings and track them
          const hasWarnings = response.status === 'partial' && response.warnings && response.warnings.length > 0;
          if (hasWarnings) {
            uploadWarnings.push({
              filename: file.name,
              warnings: response.warnings || []
            });
          }

          // Update the temporary entry with success - mark as completed immediately
          setUploadedFiles(prev => 
            prev.map(f => 
              f.id === tempFile.id 
                ? {
                    ...f,
                    id: response.document_id,
                    status: 'completed' as const,  // Mark as completed immediately
                    downloadUrl: response.download_url,
                    is_taught: true  // Assume searchable after successful upload
                  }
                : f
            )
          );

          // Refresh document list after a brief delay to sync with server
          setTimeout(() => {
            loadExistingDocuments();
          }, 1000);

        } catch (fileError) {
          console.error(`Upload error for ${file.name}:`, fileError);
          
          // Update the specific file entry to show failure
          setUploadedFiles(prev => 
            prev.map(f => 
              f.name === file.name && f.status === 'uploading'
                ? { ...f, status: 'failed' as const }
                : f
            )
          );
          
          showAlert('Upload Failed', `Failed to upload "${file.name}". Try again`);
        }
      }

      // Show success message if at least one file was uploaded
      const successfulUploads = validFiles.length;
      if (successfulUploads > 0) {
        // Check if there were any warnings
        if (uploadWarnings.length > 0) {
          // Build warning message
          let warningMessage = `${successfulUploads} document${successfulUploads > 1 ? 's' : ''} uploaded, but with warnings:\n\n`;
          
          for (const fileWarning of uploadWarnings) {
            warningMessage += `📄 ${fileWarning.filename}:\n`;
            for (const warning of fileWarning.warnings) {
              warningMessage += `  ⚠️ ${warning.message}\n`;
              if (warning.details && warning.details.length > 0) {
                warningMessage += `     Details: ${warning.details[0]}\n`;
              }
            }
            warningMessage += '\n';
          }
          
          showAlert('Upload Complete with Warnings', warningMessage.trim());
        } else {
          showAlert('Success', `${successfulUploads} document${successfulUploads > 1 ? 's' : ''} uploaded successfully!`);
        }
      }

    } catch (error) {
      console.error('Upload error:', error);
      showAlert('Error', `Failed to select documents: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsUploading(false);
    }
  };

  const handleDeleteFile = async (fileId: string) => {
    console.log('DELETE BUTTON CLICKED for fileId:', fileId);
    
    // Find the file to get its current status
    const fileToDelete = uploadedFiles.find(f => f.id === fileId);
    console.log('File to delete found:', fileToDelete);
    
    // Test if Alert.alert works
    console.log('About to show confirmation...');
    
    // Use platform-aware confirm dialog
    const confirmed = await showConfirm(
      'Delete Document', 
      'Are you sure you want to delete this document?',
      'Delete',
      'Cancel',
      true
    );
    console.log('User confirmed:', confirmed);
    
    if (!confirmed) {
      console.log('User cancelled deletion');
      return;
    }
    
    console.log('DELETE CONFIRMED for fileId:', fileId);
    console.log('File status:', fileToDelete?.status);
    console.log('Starts with temp?', fileId.startsWith('temp-'));
    
    // Set deleting state
    setDeletingFileId(fileId);
    
    try {
      // Skip deletion for temporary/uploading files - they don't exist in the database yet
      if (!fileId.startsWith('temp-') && fileToDelete?.status === 'completed') {
        console.log('CALLING DocumentService.deleteDocument...');
        const userId = user?.name || 'anonymous';
        const userRole = user?.role || 'employee';
        console.log('Using userId:', userId, 'role:', userRole);
        await DocumentService.deleteDocument(fileId, userId, userRole);
        console.log('DELETE API CALL COMPLETED');
      } else {
        console.log('SKIPPING API CALL - temp file or not completed');
      }
      
      // Remove from UI regardless
      setUploadedFiles(prev => prev.filter(f => f.id !== fileId));
      console.log('REMOVED FROM UI');
      
      // Show success message only for completed files that were actually deleted
      if (!fileId.startsWith('temp-') && fileToDelete?.status === 'completed') {
        showAlert('Success', 'Document deleted successfully.');
      }
    } catch (error: any) {
      console.error('Delete error:', error);
      const errorMessage = error?.message || 'Failed to delete document. Please try again.';
      const details = error?.response?.data?.error || error?.response?.data?.details || '';
      showAlert('Error', details ? `${errorMessage}\n\nDetails: ${details}` : errorMessage);
    } finally {
      // Clear deleting state
      setDeletingFileId(null);
    }
  };

  const handleViewFile = async (file: UploadedFile) => {
    if (file.status !== 'completed') return;
    
    try {
      // For DOC/DOCX files, directly download instead of opening viewer
      if (file.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' ||
          file.type === 'application/msword') {
        if (file.downloadUrl) {
          if (Platform.OS === 'web') {
            window.open(file.downloadUrl, '_blank');
          } else {
            Linking.openURL(file.downloadUrl);
          }
        } else {
          showAlert('Error', 'No URL for viewing');
        }
        return;
      }
      
      // For TXT and PDF files, get the full document details and open viewer
      const documents = await DocumentService.getUserDocuments();
      const fullDocument = documents.find(doc => doc.id === file.id);
      
      if (fullDocument) {
        setSelectedDocument(fullDocument);
        setViewerVisible(true);
      } else {
        // Fallback - create document object without text content
        const document: DocType = {
          id: file.id,
          filename: file.name,
          content_type: file.type || 'application/octet-stream',
          file_size: parseInt(file.size.replace(/[^0-9]/g, '')) || 0,
          upload_date: file.uploadDate,
          status: 'completed',
          download_url: file.downloadUrl || '',
          text_content: '',
          word_count: 0,
          character_count: 0
        };
        setSelectedDocument(document);
        setViewerVisible(true);
      }
    } catch (error) {
      console.error('Failed to load document:', error);
      showAlert('Error', 'Failed to load document for viewing');
    }
  };

  const closeDocumentViewer = () => {
    setViewerVisible(false);
    setSelectedDocument(null);
  };

  const getFileTypeDisplay = (contentType?: string): string => {
    if (!contentType) return 'Unknown';
    
    switch (contentType) {
      case 'text/plain':
        return 'TXT';
      case 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
      case 'application/msword':
        return 'DOC';
      case 'application/pdf':
        return 'PDF';
      default:
        return contentType.split('/')[1]?.toUpperCase() || 'Unknown';
    }
  };

  const downloadFile = (document: DocType) => {
    if (document.download_url) {
      if (Platform.OS === 'web') {
        window.open(document.download_url, '_blank');
      } else {
        Linking.openURL(document.download_url);
      }
    } else {
      showAlert('Error', 'Download URL not available for this document.');
    }
  };

  const TextViewer = ({ document }: { document: DocType }) => (
    <ScrollView style={styles.textViewer} showsVerticalScrollIndicator={true}>
      <Text style={styles.textViewerContent}>
        {document.text_content || 'No text content available for this document.'}
      </Text>
    </ScrollView>
  );

  const PDFViewer = ({ document }: { document: DocType }) => {
    if (Platform.OS === 'web') {
      // Check if we're on mobile web (using user agent or screen width)
      const isMobileWeb = typeof window !== 'undefined' && window.innerWidth <= 768;
      
      if (isMobileWeb) {
        // For mobile web, use Google Docs Viewer which handles PDFs better on mobile
        const googleDocsViewerUrl = `https://docs.google.com/viewer?url=${encodeURIComponent(document.download_url || '')}&embedded=true`;
        
        return (
          <View style={styles.pdfViewer}>
            <iframe
              src={googleDocsViewerUrl}
              style={{
                width: '100%',
                height: '100%',
                border: 'none',
                overflow: 'auto',
                WebkitOverflowScrolling: 'touch',
              }}
              title={document.filename}
              scrolling="yes"
            />
          </View>
        );
      } else {
        // For desktop web, use direct PDF embedding
        return (
          <View style={styles.pdfViewer}>
            <iframe
              src={document.download_url}
              style={{
                width: '100%',
                height: '100%',
                border: 'none',
                overflow: 'auto',
                WebkitOverflowScrolling: 'touch',
              }}
              title={document.filename}
              scrolling="yes"
            />
          </View>
        );
      }
    } else {
      // For mobile, use WebView to display PDF without download button
      return (
        <View style={styles.pdfViewer}>
          <WebView
            source={{ uri: document.download_url || '' }}
            style={{ flex: 1 }}
            onError={(error) => {
              console.log('WebView error:', error);
              showAlert('Error', 'Failed to load PDF');
            }}
            onLoadStart={() => console.log('WebView loading started')}
            onLoadEnd={() => console.log('WebView loading finished')}
            startInLoadingState={true}
            renderLoading={() => (
              <View style={styles.loadingContainer}>
                <Text>Loading PDF...</Text>
              </View>
            )}
          />
        </View>
      );
    }
  };

  const DOCXViewer = ({ document }: { document: DocType }) => (
    <View style={styles.mobileViewer}>
      <View style={styles.mobileViewerHeader}>
        <Text style={styles.mobileViewerTitle}>Text Preview</Text>
      </View>
      <ScrollView style={styles.textViewer} showsVerticalScrollIndicator={true}>
        <Text style={styles.textViewerContent}>
          {document.text_content || 'No text content available for this document.'}
        </Text>
      </ScrollView>
    </View>
  );

  const renderDocumentViewer = () => {
    if (!selectedDocument) return null;

    const contentType = selectedDocument.content_type;

    if (contentType === 'application/pdf') {
      return <PDFViewer document={selectedDocument} />;
    } else if (contentType === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') {
      return <DOCXViewer document={selectedDocument} />;
    } else if (contentType === 'text/plain') {
      return <TextViewer document={selectedDocument} />;
    } else {
      // Fallback for unknown types
      return (
        <View style={styles.fallbackViewer}>
          <Text style={styles.fallbackText}>
            Preview not available for this file type.
          </Text>
          <TouchableOpacity
            style={styles.openExternalButton}
            onPress={() => {
              if (selectedDocument.download_url) {
                if (Platform.OS === 'web') {
                  window.open(selectedDocument.download_url, '_blank');
                } else {
                  Linking.openURL(selectedDocument.download_url);
                }
              }
            }}
          >
            <Text style={styles.openExternalButtonText}>Download File</Text>
          </TouchableOpacity>
        </View>
      );
    }
  };

  const renderFileItem = (file: UploadedFile) => (
    <View key={file.id} style={styles.fileItem}>
      <View style={styles.fileInfo}>
        <Text style={styles.fileName}>{file.name}</Text>
        <Text style={styles.fileDetails}>
          {file.size} • {file.uploadDate}
          {file.type && ` • ${getFileTypeDisplay(file.type)}`}
        </Text>
        <View style={styles.statusIndicator}>
          <Text style={[
            styles.statusText,
            { 
              color: file.status === 'completed' ? '#34C759' 
                : file.status === 'uploading' ? '#FF9500'
                : file.status === 'processing' ? '#007AFF'
                : file.status === 'waiting' ? '#8E8E93'
                : '#FF3B30' 
            }
          ]}>
            {file.status === 'completed' 
             ? 'Uploaded'
             : file.status === 'uploading' ? 'Uploading...'
             : file.status === 'processing' ? 'Processing...'
             : file.status === 'waiting' ? 'Waiting...'
             : 'Failed to Upload'}
          </Text>
          {(file.status === 'uploading' || file.status === 'processing') && (
            <ActivityIndicator 
              size="small" 
              color={file.status === 'uploading' ? '#FF9500' : '#007AFF'} 
              style={{ marginLeft: 8 }}
            />
          )}
        </View>
      </View>
      <View style={styles.buttonContainer}>
        <TouchableOpacity
          style={[
            styles.viewButton,
            (file.status !== 'completed') && styles.buttonDisabled
          ]}
          onPress={() => handleViewFile(file)}
          disabled={file.status !== 'completed'}
        >
          <Text style={styles.viewButtonText}>
            {file.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' ||
             file.type === 'application/msword' ? 'Download' : 'View'}
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[
            styles.deleteButton,
            (file.status === 'uploading' || file.status === 'processing' || deletingFileId === file.id) && styles.buttonDisabled
          ]}
          onPress={() => handleDeleteFile(file.id)}
          disabled={file.status === 'uploading' || file.status === 'processing' || deletingFileId === file.id}
        >
          {deletingFileId === file.id ? (
            <ActivityIndicator size="small" color="#FF3B30" />
          ) : (
            <Text style={styles.deleteButtonText}>
              {(file.status === 'uploading' || file.status === 'processing') ? '...' : 'Delete'}
            </Text>
          )}
        </TouchableOpacity>
      </View>
    </View>
  );

  return (
    <SafeAreaView style={styles.container}>
      {isLoading ? (
        // Initial loading state
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#007AFF" />
          <Text style={styles.loadingText}>Loading documents...</Text>
        </View>
      ) : (
        <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        {/* Upload Section */}
        <View style={styles.uploadSection}>
          <Text style={styles.sectionTitle}>Add New Document</Text>
          <View style={styles.uploadArea}>
            <Text style={styles.uploadText}>
              Supported formats: PDF, DOC, DOCX, TXT
            </Text>
            <Text style={styles.uploadSubtext}>
              Maximum file size: 100MB • Multiple files supported
            </Text>
            
            {!isUploading && (
              <TouchableOpacity
                style={[styles.uploadButton, isUploading && styles.buttonDisabled]}
                onPress={handleFileUpload}
                disabled={isUploading}
              >
                {isUploading ? (
                  <ActivityIndicator size="small" color="#FFFFFF" />
                ) : (
                  <Text style={styles.uploadButtonText}>Upload Files</Text>
                )}
              </TouchableOpacity>
            )}
          </View>
        </View>

        {/* Uploaded Files Section */}
        <View style={styles.filesSection}>
          <Text style={styles.sectionTitle}>
            Uploaded Documents ({uploadedFiles.length})
          </Text>
          
          {uploadedFiles.length === 0 ? (
            <View style={styles.emptyState}>
              <Text style={styles.emptyStateText}>No documents uploaded yet</Text>
              <Text style={styles.emptyStateSubtext}>
                Upload your first document to get started
              </Text>
            </View>
          ) : (
            <View style={styles.filesList}>
              {uploadedFiles.map(renderFileItem)}
            </View>
          )}
        </View>
      </ScrollView>
      )}

      {/* Document Viewer Modal */}
      {viewerVisible && selectedDocument && (
        <Modal
          visible={viewerVisible}
          animationType="slide"
          presentationStyle="fullScreen"
          onRequestClose={closeDocumentViewer}
        >
          <SafeAreaView style={styles.modalContainer}>
            <View style={styles.modalHeader}>
              <TouchableOpacity
                style={styles.modalCloseButton}
                onPress={closeDocumentViewer}
              >
                <Text style={styles.modalCloseButtonText}>✕</Text>
              </TouchableOpacity>
              <Text style={styles.modalTitle} numberOfLines={1}>
                {selectedDocument?.filename || 'Document'}
              </Text>
              <View style={styles.modalHeaderSpacer} />
            </View>
            <View style={styles.modalContent}>
              {renderDocumentViewer()}
            </View>
          </SafeAreaView>
        </Modal>
      )}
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
  content: {
    flex: 1,
    paddingHorizontal: 24,
    ...(Platform.OS === 'web' && {
      overflow: 'auto' as any,
      maxHeight: 'calc(100vh - 100px)' as any,
    }),
  },
  uploadSection: {
    marginTop: 24,
    marginBottom: 32,
  },
  sectionTitle: {
    fontSize: 18,
    color: '#000000',
    marginBottom: 16,
    fontFamily: 'CourierPrime-Regular',
  },
  uploadArea: {
    padding: 32,
    alignItems: 'center',
    backgroundColor: 'transparent',
  },
  uploadText: {
    fontSize: 16,
    color: '#000000',
    textAlign: 'center',
    marginBottom: 8,
    fontFamily: 'CourierPrime-Regular',
  },
  uploadSubtext: {
    fontSize: 14,
    color: '#8E8E93',
    textAlign: 'center',
    marginBottom: 24,
    fontFamily: 'CourierPrime-Regular',
  },
  uploadButton: {
    backgroundColor: 'transparent',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#000000',
    width: '90%',
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  uploadButtonText: {
    color: '#007AFF',
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
  },
  filesSection: {
    marginBottom: 24,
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
  filesList: {
    gap: 12,
  },
  fileItem: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    backgroundColor: 'transparent',
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#000000',
  },
  fileInfo: {
    flex: 1,
  },
  fileName: {
    fontSize: 16,
    color: '#000000',
    marginBottom: 4,
    fontFamily: 'CourierPrime-Regular',
  },
  fileDetails: {
    fontSize: 14,
    color: '#8E8E93',
    marginBottom: 8,
    fontFamily: 'CourierPrime-Regular',
  },
  statusIndicator: {
    alignSelf: 'flex-start',
    flexDirection: 'row',
    alignItems: 'center',
  },
  statusText: {
    fontSize: 12,
    fontFamily: 'CourierPrime-Regular',
    fontWeight: 'bold',
  },
  deleteButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    backgroundColor: '#FFFFFF',
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#000000',
    minWidth: 80,
    alignItems: 'center',
  },
  deleteButtonText: {
    color: '#FF3B30',
    fontSize: 14,
    fontFamily: 'CourierPrime-Regular',
  },
  buttonContainer: {
    flexDirection: 'column',
    gap: 8,
    minWidth: 80,
  },
  viewButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    backgroundColor: '#FFFFFF',
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#000000',
    minWidth: 80,
    alignItems: 'center',
  },
  viewButtonText: {
    color: '#007AFF',
    fontSize: 14,
    fontFamily: 'CourierPrime-Regular',
  },
  modalContainer: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#E5E5EA',
    paddingHorizontal: 16,
    paddingVertical: 12,
    paddingTop: 20,
  },
  modalCloseButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'transparent',
    alignItems: 'center',
    justifyContent: 'center',
  },
  modalCloseButtonText: {
    color: '#FF0000',
    fontSize: 24,
    fontFamily: 'CourierPrime-Bold',
    fontWeight: 'bold',
  },
  modalTitle: {
    flex: 1,
    fontSize: 16,
    color: '#000000',
    textAlign: 'center',
    marginHorizontal: 16,
    fontFamily: 'CourierPrime-Regular',
  },
  modalHeaderSpacer: {
    width: 40, // Same width as close button to center title
  },
  modalContent: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  openExternalButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    backgroundColor: '#FFFFFF',
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#000000',
  },
  openExternalButtonText: {
    color: '#007AFF',
    fontSize: 14,
    fontFamily: 'CourierPrime-Regular',
  },
  fallbackViewer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
  },
  fallbackText: {
    fontSize: 16,
    color: '#8E8E93',
    textAlign: 'center',
    marginBottom: 24,
    fontFamily: 'CourierPrime-Regular',
  },
  textViewer: {
    flex: 1,
    padding: 16,
    backgroundColor: '#FFFFFF',
  },
  textViewerContent: {
    fontSize: 14,
    lineHeight: 20,
    color: '#000000',
    fontFamily: 'CourierPrime-Regular',
  },
  pdfViewer: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  mobileViewer: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  mobileViewerHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#FFFFFF',
  },
  mobileViewerTitle: {
    fontSize: 16,
    color: '#000000',
    fontFamily: 'CourierPrime-Regular',
  },
  downloadButton: {
    backgroundColor: '#007AFF',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 4,
    margin: 10,
    alignSelf: 'center',
  },
  downloadButtonText: {
    color: '#FFFFFF',
    fontSize: 14,
    fontFamily: 'CourierPrime-Bold',
    textAlign: 'center',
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
});
