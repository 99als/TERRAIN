import React, { useState, useEffect } from 'react';
import { StatusBar } from 'expo-status-bar';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { TouchableOpacity, Text, StyleSheet, View, Modal, Pressable, Image, Alert, Platform } from 'react-native';
import { useFonts } from 'expo-font';
import * as SplashScreen from 'expo-splash-screen';
import { SafeAreaProvider } from 'react-native-safe-area-context';

// Keep the splash screen visible while we fetch resources
SplashScreen.preventAutoHideAsync();

// Set document title for web
if (Platform.OS === 'web' && typeof document !== 'undefined') {
  document.title = 'TERRAIN';
}

// Screens
import LoginScreen from './src/screens/LoginScreen';
import ChatbotScreen from './src/screens/ChatbotScreen';
import UploadDocsScreen from './src/screens/UploadDocsScreen';
import ViewLogsScreen from './src/screens/ViewLogsScreen';
import ViewDocsScreen from './src/screens/ViewDocsScreen';
import ModifyPasswordsScreen from './src/screens/ModifyPasswordsScreen';

// Authentication
import { AuthProvider, useAuth } from './src/services/AuthContext';

// Types
import { RootStackParamList } from './src/types/navigation';

const Stack = createStackNavigator<RootStackParamList>();

// Component that handles authenticated navigation
function AuthenticatedApp() {
  const [showMenu, setShowMenu] = useState(false);
  const [currentModal, setCurrentModal] = useState<'none' | 'docs' | 'upload' | 'logs' | 'passwords'>('none');
  const { logout, user } = useAuth();

  // Custom header logo component
  const HeaderLogo = () => (
    <View style={styles.logoContainer}>
      <Image 
        source={require('./assets/TERRAINLogo.png')} 
        style={styles.logoImage}
        resizeMode="contain"
      />
    </View>
  );

  const handleMenuPress = () => {
    console.log('Menu button pressed!');
    setShowMenu(true);
  };

  const handleMenuItemPress = async (action: string) => {
    console.log('Menu item pressed:', action);
    setShowMenu(false);
    
    switch (action) {
      case 'docs':
        console.log('Opening ViewDocs modal');
        setCurrentModal('docs');
        break;
      case 'upload':
        if (user?.role === 'admin') {
          console.log('Opening UploadDocs modal');
          setCurrentModal('upload');
        } else {
          Alert.alert('Access Denied', 'Admin privileges required for this feature.');
        }
        break;
      case 'logs':
        if (user?.role === 'admin') {
          console.log('Opening ViewLogs modal');
          setCurrentModal('logs');
        } else {
          Alert.alert('Access Denied', 'Admin privileges required for this feature.');
        }
        break;
      case 'passwords':
        if (user?.role === 'admin') {
          console.log('Opening ModifyPasswords modal');
          setCurrentModal('passwords');
        } else {
          Alert.alert('Access Denied', 'Admin privileges required for this feature.');
        }
        break;
      case 'logout':
        console.log('Logging out');
        await logout();
        break;
    }
  };

  const HeaderMenuButton = () => {
    return (
      <TouchableOpacity
        style={styles.menuButton}
        onPress={handleMenuPress}
        activeOpacity={0.7}
      >
        <Image 
          source={require('./assets/hamburger-menu.png')} 
          style={styles.menuIcon}
          resizeMode="contain"
        />
      </TouchableOpacity>
    );
  };

  const CustomMenu = () => (
    <Modal
      visible={showMenu}
      transparent={true}
      animationType="fade"
      onRequestClose={() => setShowMenu(false)}
    >
      <Pressable 
        style={styles.modalOverlay} 
        onPress={() => setShowMenu(false)}
      >
        <View style={styles.menuContainer}>
          <TouchableOpacity
            style={styles.menuItem}
            onPress={() => handleMenuItemPress('docs')}
          >
            <Text style={styles.menuItemText}>View Documents</Text>
          </TouchableOpacity>

          {/* Admin-only menu items */}
          {user?.role === 'admin' && (
            <>
              <TouchableOpacity
                onPress={() => handleMenuItemPress('upload')}
                style={styles.menuItem}
              >
                <Text style={styles.menuItemText}>Modify Documents</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.menuItem}
                onPress={() => handleMenuItemPress('logs')}
              >
                <Text style={styles.menuItemText}>View Logs</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.menuItem}
                onPress={() => handleMenuItemPress('passwords')}
              >
                <Text style={styles.menuItemText}>Modify Passwords</Text>
              </TouchableOpacity>
            </>
          )}
          
          <View style={styles.menuSeparator} />
          
          <TouchableOpacity
            style={[styles.menuItem, styles.logoutItem]}
            onPress={() => handleMenuItemPress('logout')}
          >
            <Text style={[styles.menuItemText, styles.logoutText]}>Logout</Text>
          </TouchableOpacity>
        </View>
      </Pressable>
    </Modal>
  );

  const closeModal = () => {
    setCurrentModal('none');
  };

  // Mock navigation object for screens that still expect navigation props
  const mockNavigation = {
    navigate: () => {},
    goBack: () => {},
    reset: () => {},
    setParams: () => {},
    dispatch: () => {},
    setOptions: () => {},
    isFocused: () => true,
    canGoBack: () => false,
    getId: () => '',
    getParent: () => undefined,
    getState: () => ({}),
    addListener: () => () => {},
    removeListener: () => {},
  };

  return (
    <>
      {/* Persistent Chat Interface */}
      <View style={styles.container}>
        {/* Custom Header */}
        <View style={styles.header}>
          <HeaderLogo />
          <HeaderMenuButton />
        </View>
        
        {/* Chat Content */}
        <ChatbotScreen navigation={mockNavigation as any} />
      </View>

      {/* Modal Screens */}
      {currentModal === 'docs' && (
        <Modal
          visible={true}
          animationType="slide"
          presentationStyle="pageSheet"
          onRequestClose={closeModal}
        >
          <View style={styles.modalScreen}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Documents</Text>
              <TouchableOpacity onPress={closeModal} style={styles.closeButton}>
                <Text style={styles.closeButtonText}>✕</Text>
              </TouchableOpacity>
            </View>
            <ViewDocsScreen navigation={mockNavigation as any} />
          </View>
        </Modal>
      )}

      {user?.role === 'admin' && currentModal === 'upload' && (
        <Modal
          visible={true}
          animationType="slide"
          presentationStyle="pageSheet"
          onRequestClose={closeModal}
        >
          <View style={styles.modalScreen}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Modify Documents</Text>
              <TouchableOpacity onPress={closeModal} style={styles.closeButton}>
                <Text style={styles.closeButtonText}>✕</Text>
              </TouchableOpacity>
            </View>
            <UploadDocsScreen navigation={mockNavigation as any} />
          </View>
        </Modal>
      )}

      {user?.role === 'admin' && currentModal === 'logs' && (
        <Modal
          visible={true}
          animationType="slide"
          presentationStyle="pageSheet"
          onRequestClose={closeModal}
        >
          <View style={styles.modalScreen}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>User Logs</Text>
              <TouchableOpacity onPress={closeModal} style={styles.closeButton}>
                <Text style={styles.closeButtonText}>✕</Text>
              </TouchableOpacity>
            </View>
            <ViewLogsScreen navigation={mockNavigation as any} />
          </View>
        </Modal>
      )}

      {user?.role === 'admin' && currentModal === 'passwords' && (
        <Modal
          visible={true}
          animationType="slide"
          presentationStyle="pageSheet"
          onRequestClose={closeModal}
        >
          <View style={styles.modalScreen}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Modify Passwords</Text>
              <TouchableOpacity onPress={closeModal} style={styles.closeButton}>
                <Text style={styles.closeButtonText}>✕</Text>
              </TouchableOpacity>
            </View>
            <ModifyPasswordsScreen navigation={mockNavigation as any} />
          </View>
        </Modal>
      )}

      {/* Hamburger Menu */}
      <CustomMenu />
    </>
  );
}

// Main navigation component that switches between login and authenticated app
function MainNavigator() {
  const { isAuthenticated } = useAuth();

  if (isAuthenticated) {
    return <AuthenticatedApp />;
  }

  return (
    <Stack.Navigator>
      <Stack.Screen 
        name="Login" 
        component={LoginScreen}
        options={{
          headerShown: false,
        }}
      />
    </Stack.Navigator>
  );
}

export default function App() {
  const [fontsLoaded] = useFonts({
    'CourierPrime-Regular': require('./assets/fonts/CourierPrime-Regular.ttf'),
    'CourierPrime-Bold': require('./assets/fonts/CourierPrime-Bold.ttf'),
    'CourierPrime-Italic': require('./assets/fonts/CourierPrime-Italic.ttf'),
    'CourierPrime-BoldItalic': require('./assets/fonts/CourierPrime-BoldItalic.ttf'),
  });

  // Set document title for web platform
  React.useEffect(() => {
    if (Platform.OS === 'web' && typeof document !== 'undefined') {
      document.title = 'TERRAIN';
    }
  }, []);

  React.useEffect(() => {
    async function prepare() {
      if (fontsLoaded) {
        // Hide the splash screen once fonts are loaded
        await SplashScreen.hideAsync();
      }
    }
    prepare();
  }, [fontsLoaded]);

  if (!fontsLoaded) {
    // Return null while fonts are loading
    return null;
  }

  return (
    <SafeAreaProvider>
      <AuthProvider>
        <NavigationContainer
          documentTitle={{
            formatter: () => 'TERRAIN'
          }}
        >
          <StatusBar style="auto" />
          <MainNavigator />
        </NavigationContainer>
      </AuthProvider>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: '#FFFFFF',
    paddingHorizontal: 24,
    paddingVertical: 20,
    paddingTop: 35,
    height: 125,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 4,
    },
    shadowOpacity: 0.25,
    shadowRadius: 6,
    elevation: 8,
  },
  logoContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'flex-start',
    flex: 1,
    paddingVertical: 4,
  },
  logoImage: {
    height: 76, // Increased from 60 to 76 (leaving some margin in the 100px header)
    width: '80%',
    maxHeight: 76,
    maxWidth: 300,
  },
  menuButton: {
    marginRight: 0,
    padding: 12,
    backgroundColor: 'transparent',
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  menuIcon: {
    width: 40,
    height: 40,
    tintColor: '#000000',
  },
  modalScreen: {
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
    paddingTop: 20, // Reduced from 50 to 20
  },
  modalTitle: {
    fontSize: 24,
    fontWeight: '600',
    color: '#000000',
    fontFamily: 'CourierPrime-Regular',
  },
  closeButton: {
    padding: 8,
    borderRadius: 20,
    backgroundColor: 'transparent',
    minWidth: 36,
    alignItems: 'center',
  },
  closeButtonText: {
    fontSize: 24,
    color: '#FF0000',
    fontFamily: 'CourierPrime-Regular',
    fontWeight: 'bold',
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.7)',
    justifyContent: 'flex-start',
    alignItems: 'flex-end',
    paddingTop: 100,
  },
  menuContainer: {
    backgroundColor: 'transparent',
    borderRadius: 4,
    paddingVertical: 20,
    width: '100%',
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.25,
    shadowRadius: 3.84,
    elevation: 5,
  },
  menuItem: {
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderBottomWidth: 0,
  },
  menuItemText: {
    fontSize: 22,
    color: '#FFFFFF',
    fontFamily: 'CourierPrime-Regular',
    textAlign: 'right',
  },
  menuSeparator: {
    height: 1,
    backgroundColor: '#E5E5EA',
    marginVertical: 4,
  },
  logoutItem: {
    backgroundColor: 'transparent',
  },
  logoutText: {
    color: '#FF3B30',
    fontFamily: 'CourierPrime-Regular',
    fontSize: 22,
    textAlign: 'right',
  },
});
