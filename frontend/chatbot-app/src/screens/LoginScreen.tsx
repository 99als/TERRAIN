import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  KeyboardAvoidingView,
  Platform,
  Image,
} from 'react-native';
import { StackNavigationProp } from '@react-navigation/stack';
import { RootStackParamList } from '../types/navigation';
import { useAuth } from '../services/AuthContext';

type LoginScreenNavigationProp = StackNavigationProp<RootStackParamList, 'Login'>;

interface Props {
  navigation: LoginScreenNavigationProp;
}

export default function LoginScreen({ navigation }: Props) {
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();

  const handleLogin = async () => {
    if (!name.trim() || !password.trim()) {
      Alert.alert('Error', 'Please enter both name and password');
      return;
    }

    setIsLoading(true);
    
    try {
      const success = await login(name.trim(), password);
      
      if (!success) {
        Alert.alert('Error', 'Invalid password. Please check your credentials.');
      }
      // If successful, the AuthContext will automatically navigate to the authenticated app
    } catch (error: any) {
      Alert.alert('Error', error.message || 'Login failed. Probably a network connection problem.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSignUp = () => {
    Alert.alert(
      'Sign Up',
      'Contact your administrator to create a new account.',
      [{ text: 'OK' }]
    );
  };

  return (
    <KeyboardAvoidingView 
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <View style={styles.content}>
        {/* Logo Area */}
        <View style={styles.logoContainer}>
          <Image 
            source={require('../../assets/TERRAINLogo.png')} 
            style={styles.logoImage}
            resizeMode="contain"
          />
        </View>

        {/* Login Form */}
        <View style={styles.formContainer}>
          <TextInput
            style={styles.input}
            placeholder="Name"
            value={name}
            onChangeText={setName}
            autoCapitalize="sentences"
            autoCorrect={false}
            autoComplete="name"
          />
          
          <TextInput
            style={styles.input}
            placeholder="Password"
            value={password}
            onChangeText={setPassword}
            secureTextEntry
            autoCapitalize="none"
            autoCorrect={false}
          />

          <TouchableOpacity
            style={[styles.signInButton, isLoading && styles.buttonDisabled]}
            onPress={handleLogin}
            disabled={isLoading}
          >
            <Text style={styles.signInButtonText}>
              {isLoading ? 'Signing In...' : 'Sign In'}
            </Text>
          </TouchableOpacity>
        </View>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  content: {
    flex: 1,
    paddingHorizontal: 24,
    justifyContent: 'center',
  },
  logoContainer: {
    alignItems: 'center',
    marginBottom: 48,
  },
  logoImage: {
    width: '90%',
    height: 200,
    marginBottom: 4,
  },
  formContainer: {
    marginBottom: 32,
  },
  input: {
    height: 48,
    borderWidth: 1,
    borderColor: '#007AFF',
    borderRadius: 8,
    paddingHorizontal: 16,
    fontSize: 16,
    backgroundColor: 'transparent',
    marginBottom: 16,
    fontFamily: 'CourierPrime-Regular',
    textAlign: 'center',
  },
  signInButton: {
    height: 48,
    backgroundColor: '#007AFF',
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 16,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  signInButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
    fontWeight: '600',
  },
  signUpButton: {
    paddingVertical: 12,
    alignItems: 'center',
  },
  signUpButtonText: {
    color: '#007AFF',
    fontSize: 16,
    fontFamily: 'CourierPrime-Regular',
  },
  footer: {
    alignItems: 'center',
  },
  credentialsBox: {
    backgroundColor: '#F0F8FF',
    borderRadius: 8,
    padding: 16,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#007AFF',
    width: '100%',
  },
  credentialsTitle: {
    color: '#007AFF',
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 8,
    fontFamily: 'CourierPrime-Regular',
    fontWeight: '600',
  },
  credentialsText: {
    color: '#007AFF',
    fontSize: 14,
    textAlign: 'center',
    lineHeight: 20,
    fontFamily: 'CourierPrime-Regular',
  },
  footerText: {
    color: '#8E8E93',
    fontSize: 14,
    textAlign: 'center',
    marginBottom: 8,
    fontFamily: 'CourierPrime-Regular',
  },
});
