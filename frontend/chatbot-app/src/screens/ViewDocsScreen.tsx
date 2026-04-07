import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  Alert,
  TextInput,
  Platform,
  Linking,
  Modal,
  ScrollView,
  Dimensions,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StackNavigationProp } from '@react-navigation/stack';
import { RootStackParamList } from '../types/navigation';
import DocumentService, { Document as DocType } from '../services/DocumentService';
import { WebView } from 'react-native-webview';

// Platform-aware alert functions
const showAlert = (title: string, message?: string) => {
  if (Platform.OS === 'web') {
    window.alert(message ? `${title}\n\n${message}` : title);
  } else {
    Alert.alert(title, message);
  }
};

type ViewDocsScreenNavigationProp = StackNavigationProp<RootStackParamList, 'ViewDocs'>;

interface Props {
  navigation: ViewDocsScreenNavigationProp;
}

export default function ViewDocsScreen({ navigation }: Props) {
  const [documents, setDocuments] = useState<DocType[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedType, setSelectedType] = useState<'all' | 'pdf' | 'docx' | 'txt'>('all');
  const [viewerVisible, setViewerVisible] = useState(false);
  const [selectedDocument, setSelectedDocument] = useState<DocType | null>(null);

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    // Only show refresh indicator if not initial load
    if (documents.length > 0) {
      setIsRefreshing(true);
    } else {
      setIsLoading(true);
    }
    
    try {
      console.log('Loading all documents from DocumentService...');
      
      // Load all documents without user filter
      const docs = await DocumentService.getUserDocuments(undefined, 100); // No user filter, higher limit
      console.log('Raw API response:', docs);
      console.log('Number of documents loaded:', docs?.length || 0);
      
      if (docs && docs.length > 0) {
        console.log('First document:', docs[0]);
      } else {
        console.log('No documents found in database');
      }
      
      setDocuments(docs || []);
    } catch (error) {
      console.error('Error loading documents:', error);
      console.error('Error details:', {
        message: error instanceof Error ? error.message : 'Unknown error',
        stack: error instanceof Error ? error.stack : undefined
      });
      showAlert('Error', 'Failed to load documents. Please try again.');
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  const filteredDocuments = documents.filter(doc => {
    const matchesSearch = doc.filename.toLowerCase().includes(searchQuery.toLowerCase());
    
    // Map content types to simple types for filtering
    let docType = 'other';
    if (doc.content_type === 'application/pdf') docType = 'pdf';
    else if (doc.content_type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') docType = 'docx';
    else if (doc.content_type === 'text/plain') docType = 'txt';
    
    const matchesType = selectedType === 'all' || docType === selectedType;
    
    return matchesSearch && matchesType;
  });

  const getTypeIcon = (contentType: string) => {
    if (contentType === 'application/pdf') return 'PDF';
    if (contentType === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') return 'DOC';
    if (contentType === 'text/plain') return 'TXT';
    return 'FILE';
  };

  const getDisplayName = (filename: string) => {
    // Remove common file extensions for cleaner display
    return filename
      .replace(/\.(pdf|txt|docx?|doc)$/i, '');
  };

  const getFileExtension = (contentType: string) => {
    if (contentType === 'application/pdf') return 'PDF';
    if (contentType === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') return 'DOCX';
    if (contentType === 'text/plain') return 'TXT';
    return 'FILE';
  };

  // Document Viewer Components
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

  const openDocumentViewer = (document: DocType) => {
    setSelectedDocument(document);
    setViewerVisible(true);
  };

  const closeDocumentViewer = () => {
    setViewerVisible(false);
    setSelectedDocument(null);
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

  const handleDocumentPress = (document: DocType) => {
    const contentType = document.content_type;
    
    // For DOC/DOCX files, directly download instead of opening viewer
    if (contentType === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' ||
        contentType === 'application/msword') {
      if (document.download_url) {
        if (Platform.OS === 'web') {
          window.open(document.download_url, '_blank');
        } else {
          Linking.openURL(document.download_url);
        }
      } else {
        showAlert('Error', 'Download URL not available for this document.');
      }
      return;
    }
    
    // For TXT and PDF files, open the built-in document viewer
    openDocumentViewer(document);
  };

  const renderDocumentItem = ({ item }: { item: DocType }) => {
    const isDocFile = item.content_type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' ||
                      item.content_type === 'application/msword';
    
    return (
      <TouchableOpacity
        style={styles.documentItem}
        onPress={() => handleDocumentPress(item)}
      >
        <View style={styles.documentHeader}>
          <View style={styles.documentInfo}>
            <View style={styles.documentDetails}>
              <Text style={styles.documentName}>{getDisplayName(item.filename)}</Text>
              <Text style={styles.documentMeta}>
                {DocumentService.formatFileSize(item.file_size)} • Uploaded {new Date(item.upload_date).toLocaleDateString()}
                {isDocFile && ' • Tap to download'}
              </Text>
            </View>
          </View>
          <Text style={styles.documentIcon} numberOfLines={1}>{getTypeIcon(item.content_type)}</Text>
        </View>
      </TouchableOpacity>
    );
  };

  const renderTypeFilter = (type: typeof selectedType, label: string) => (
    <TouchableOpacity
      style={[
        styles.filterButton,
        selectedType === type && styles.filterButtonActive
      ]}
      onPress={() => setSelectedType(type)}
    >
      <Text style={[
        styles.filterButtonText,
        selectedType === type && styles.filterButtonTextActive
      ]}>
        {label}
      </Text>
    </TouchableOpacity>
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
        <>
          {/* Search Bar */}
          <View style={styles.searchContainer}>
            <TextInput
              style={styles.searchInput}
              placeholder="Search documents..."
              value={searchQuery}
              onChangeText={setSearchQuery}
              clearButtonMode="while-editing"
            />
          </View>

          {/* Type Filter */}
          <View style={styles.filterContainer}>
            {renderTypeFilter('all', 'All')}
            {renderTypeFilter('pdf', 'PDF')}
            {renderTypeFilter('docx', 'DOCX')}
            {renderTypeFilter('txt', 'TXT')}
          </View>

          {/* Documents List */}
          <FlatList
            style={styles.documentsList}
            data={filteredDocuments}
            renderItem={renderDocumentItem}
            keyExtractor={(item) => item.id}
            showsVerticalScrollIndicator={false}
            refreshControl={
              <RefreshControl
                refreshing={isRefreshing}
                onRefresh={loadDocuments}
                tintColor="#007AFF"
              />
            }
            ListEmptyComponent={
              <View style={styles.emptyState}>
                <Text style={styles.emptyStateText}>No documents found</Text>
                <Text style={styles.emptyStateSubtext}>
                  {searchQuery 
                    ? `No documents match "${searchQuery}"`
                    : 'No documents available'
                  }
                </Text>
              </View>
            }
          />
        </>
      )}

      {/* Document Viewer Modal */}
      <Modal
        visible={viewerVisible}
        animationType="slide"
        presentationStyle="fullScreen"
        onRequestClose={closeDocumentViewer}
      >
        <SafeAreaView style={styles.modalContainer}>
          {/* Modal Header */}
          <View style={styles.modalHeader}>
            <TouchableOpacity
              style={styles.closeButton}
              onPress={closeDocumentViewer}
            >
              <Text style={styles.closeButtonText}>✕</Text>
            </TouchableOpacity>
            <Text style={styles.modalTitle} numberOfLines={1}>
              {selectedDocument?.filename || 'Document'}
            </Text>
            <View style={styles.modalHeaderSpacer} />
          </View>

          {/* Document Viewer Content */}
          <View style={styles.modalContent}>
            {renderDocumentViewer()}
          </View>
        </SafeAreaView>
      </Modal>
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
  searchContainer: {
    paddingHorizontal: 24,
    paddingVertical: 16,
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
    color: '#007AFF',
    fontFamily: 'CourierPrime-Regular',
  },
  filterButtonTextActive: {
    color: '#FFFFFF',
  },
  documentsList: {
    flex: 1,
    paddingHorizontal: 24,
    ...(Platform.OS === 'web' && {
      overflow: 'auto' as any,
      maxHeight: 'calc(100vh - 250px)' as any,
    }),
  },
  documentItem: {
    backgroundColor: '#FFFFFF',
    borderRadius: 4,
    padding: 16,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: '#000000',
    position: 'relative',
  },
  documentHeader: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    justifyContent: 'space-between',
  },
  documentInfo: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'flex-start',
  },
  documentIcon: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#007AFF',
    fontFamily: 'CourierPrime-Bold',
    position: 'absolute',
    top: 8,
    right: 8,
  },
  documentDetails: {
    flex: 1,
  },
  documentName: {
    fontSize: 16,
    color: '#000000',
    marginBottom: 4,
    fontFamily: 'CourierPrime-Regular',
  },
  documentMeta: {
    fontSize: 12,
    color: '#8E8E93',
    marginBottom: 4,
    fontFamily: 'CourierPrime-Regular',
  },
  documentStatus: {
    fontSize: 12,
    color: '#666666',
    fontFamily: 'CourierPrime-Regular',
  },
  documentDescription: {
    fontSize: 14,
    color: '#666666',
    lineHeight: 20,
    fontFamily: 'CourierPrime-Regular',
  },
  deleteButton: {
    width: 24,
    height: 24,
    borderRadius: 12,
    backgroundColor: '#FF3B30',
    justifyContent: 'center',
    alignItems: 'center',
  },
  deleteButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
  },
  tagsContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginTop: 12,
    gap: 6,
  },
  tag: {
    backgroundColor: '#E3F2FD',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 4,
  },
  tagText: {
    fontSize: 12,
    color: '#1976D2',
    fontFamily: 'CourierPrime-Regular',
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
  // Document Viewer Modal Styles
  modalContainer: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#FFFFFF',
  },
  closeButton: {
    width: 40,
    height: 40,
    alignItems: 'center',
    justifyContent: 'center',
  },
  closeButtonText: {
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
  // Viewer Components Styles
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
  openExternalButton: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 4,
    backgroundColor: 'transparent',
    borderWidth: 1,
    borderColor: '#000000',
  },
  openExternalButtonText: {
    color: '#007AFF',
    fontSize: 12,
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
