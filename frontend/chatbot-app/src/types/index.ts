export interface ImageReference {
  image_id: string;
  storage_url: string;
  page_number: number;
  source_chunk?: number;
  source_filename?: string;
  position?: string;
}

export interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: string;
  conversationId?: string;
  responseTime?: number; // Response time in milliseconds for bot messages
  imageReferences?: ImageReference[]; // NEW: Image references from backend
}

export interface Conversation {
  id: string;
  title: string;
  lastMessage: string;
  timestamp: string;
  messages: Message[];
}

export interface ApiResponse {
  response: string;
  conversation_id: string;
  timestamp: string;
  error?: boolean;
  image_references?: ImageReference[]; // NEW: Image references from backend
}

export interface User {
  name: string;
  role: 'employee' | 'admin';
  loginTimestamp: string;
}

export interface AuthContextType {
  user: User | null;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
  isAuthenticated: boolean;
}
