import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  ActivityIndicator,
  ScrollView,
  Platform,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StackNavigationProp } from '@react-navigation/stack';
import { RootStackParamList } from '../types/navigation';
import { useAuth } from '../services/AuthContext';

type ModifyPasswordsScreenNavigationProp = StackNavigationProp<RootStackParamList, 'ModifyPasswords'>;

interface Props {
  navigation: ModifyPasswordsScreenNavigationProp;
}

// Backend API URL - change this to match your Firebase Functions URL
const API_BASE_URL = 'https://us-central1-team89-chatbot-dev.cloudfunctions.net';

export default function ModifyPasswordsScreen({ navigation }: Props) {
  const [newGeneralPassword, setNewGeneralPassword] = useState('');
  const [newAdminPassword, setNewAdminPassword] = useState('');
  const [currentGeneralPassword, setCurrentGeneralPassword] = useState('');
  const [currentAdminPassword, setCurrentAdminPassword] = useState('');
  const [isLoadingGeneral, setIsLoadingGeneral] = useState(false);
  const [isLoadingAdmin, setIsLoadingAdmin] = useState(false);
  const [isFetching, setIsFetching] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    fetchCurrentPasswords();
  }, []);

  const fetchCurrentPasswords = async () => {
    setIsFetching(true);
    try {
      const response = await fetch(`${API_BASE_URL}/get_passwords`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error('Failed to fetch passwords');
      }

      const data = await response.json();
      setCurrentGeneralPassword(data.employeePassword);
      setCurrentAdminPassword(data.adminPassword);
    } catch (error) {
      console.error('Error fetching passwords:', error);
      Alert.alert('Error', 'Failed to fetch current passwords. Please try again.');
    } finally {
      setIsFetching(false);
    }
  };

  const handleUpdateGeneralPassword = async () => {
    console.log('handleUpdateGeneralPassword called');
    console.log('newGeneralPassword:', newGeneralPassword);
    console.log('currentAdminPassword:', currentAdminPassword);
    
    // Validation
    if (!newGeneralPassword.trim()) {
      console.log('Validation failed: General password is required');
      if (Platform.OS === 'web') {
        window.alert('Error: General password is required');
      } else {
        Alert.alert('Error', 'General password is required');
      }
      return;
    }

    if (newGeneralPassword.length < 3) {
      console.log('Validation failed: Password too short');
      if (Platform.OS === 'web') {
        window.alert('Error: Password must be at least 3 characters long');
      } else {
        Alert.alert('Error', 'Password must be at least 3 characters long');
      }
      return;
    }

    if (newGeneralPassword === currentAdminPassword) {
      console.log('Validation failed: Passwords must be different');
      if (Platform.OS === 'web') {
        window.alert('Error: General and admin passwords must be different');
      } else {
        Alert.alert('Error', 'General and admin passwords must be different');
      }
      return;
    }

    // Confirmation dialog
    console.log('Showing confirmation dialog');
    if (Platform.OS === 'web') {
      const confirmed = window.confirm('Are you sure you want to update the general password?');
      if (confirmed) {
        performPasswordUpdate(newGeneralPassword, currentAdminPassword, 'general');
      }
    } else {
      Alert.alert(
        'Confirm Update',
        'Are you sure you want to update the general password?',
        [
          { text: 'Cancel', style: 'cancel' },
          {
            text: 'Update',
            onPress: () => performPasswordUpdate(newGeneralPassword, currentAdminPassword, 'general'),
            style: 'destructive',
          },
        ]
      );
    }
  };

  const handleUpdateAdminPassword = async () => {
    console.log('handleUpdateAdminPassword called');
    console.log('newAdminPassword:', newAdminPassword);
    console.log('currentGeneralPassword:', currentGeneralPassword);
    
    // Validation
    if (!newAdminPassword.trim()) {
      console.log('Validation failed: Admin password is required');
      if (Platform.OS === 'web') {
        window.alert('Error: Admin password is required');
      } else {
        Alert.alert('Error', 'Admin password is required');
      }
      return;
    }

    if (newAdminPassword.length < 3) {
      console.log('Validation failed: Password too short');
      if (Platform.OS === 'web') {
        window.alert('Error: Password must be at least 3 characters long');
      } else {
        Alert.alert('Error', 'Password must be at least 3 characters long');
      }
      return;
    }

    if (newAdminPassword === currentGeneralPassword) {
      console.log('Validation failed: Passwords must be different');
      if (Platform.OS === 'web') {
        window.alert('Error: General and admin passwords must be different');
      } else {
        Alert.alert('Error', 'General and admin passwords must be different');
      }
      return;
    }

    // Confirmation dialog
    console.log('Showing confirmation dialog');
    if (Platform.OS === 'web') {
      const confirmed = window.confirm('Are you sure you want to update the admin password?');
      if (confirmed) {
        performPasswordUpdate(currentGeneralPassword, newAdminPassword, 'admin');
      }
    } else {
      Alert.alert(
        'Confirm Update',
        'Are you sure you want to update the admin password?',
        [
          { text: 'Cancel', style: 'cancel' },
          {
            text: 'Update',
            onPress: () => performPasswordUpdate(currentGeneralPassword, newAdminPassword, 'admin'),
            style: 'destructive',
          },
        ]
      );
    }
  };

  const performPasswordUpdate = async (genPass: string, adminPass: string, type: 'general' | 'admin') => {
    console.log('performPasswordUpdate called', { type, genPass, adminPass });
    const setLoading = type === 'general' ? setIsLoadingGeneral : setIsLoadingAdmin;
    setLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/update_passwords`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          employeePassword: genPass,
          adminPassword: adminPass,
          modifiedBy: user?.name || 'unknown-admin',
        }),
      });

      console.log('Response status:', response.status);
      
      if (!response.ok) {
        const errorData = await response.json();
        console.error('Error response:', errorData);
        throw new Error(errorData.error || 'Failed to update passwords');
      }

      const responseData = await response.json();
      console.log('Success response:', responseData);

      if (Platform.OS === 'web') {
        window.alert(`Success: ${type === 'general' ? 'General' : 'Admin'} password updated successfully.`);
        // Clear input and refresh
        if (type === 'general') {
          setNewGeneralPassword('');
        } else {
          setNewAdminPassword('');
        }
        fetchCurrentPasswords();
      } else {
        Alert.alert(
          'Success',
          `${type === 'general' ? 'General' : 'Admin'} password updated successfully.`,
          [
            {
              text: 'OK',
              onPress: () => {
                // Clear input and refresh
                if (type === 'general') {
                  setNewGeneralPassword('');
                } else {
                  setNewAdminPassword('');
                }
                fetchCurrentPasswords();
              },
            },
          ]
        );
      }
    } catch (error: any) {
      console.error('Error updating password:', error);
      if (Platform.OS === 'web') {
        window.alert(`Error: ${error.message || 'Failed to update password. Please try again.'}`);
      } else {
        Alert.alert('Error', error.message || 'Failed to update password. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  if (isFetching) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#007AFF" />
          <Text style={styles.loadingText}>Loading current passwords...</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView style={styles.scrollView} contentContainerStyle={styles.scrollContent}>
        <View style={styles.content}>
          {/* General Password Section */}
          <View style={styles.passwordSection}>
            <Text style={styles.sectionTitle}>General Password</Text>
            
            <View style={styles.currentPasswordBox}>
              <Text style={styles.currentPasswordLabel}>Current:</Text>
              <Text style={styles.currentPasswordText}>{currentGeneralPassword}</Text>
            </View>

            <View style={styles.updateRow}>
              <TextInput
                style={styles.input}
                value={newGeneralPassword}
                onChangeText={setNewGeneralPassword}
                placeholder="New general password"
                autoCapitalize="none"
                autoCorrect={false}
                secureTextEntry={false}
              />
              <TouchableOpacity
                style={[styles.updateButton, isLoadingGeneral && styles.buttonDisabled]}
                onPress={handleUpdateGeneralPassword}
                disabled={isLoadingGeneral}
              >
                {isLoadingGeneral ? (
                  <ActivityIndicator size="small" color="#FFFFFF" />
                ) : (
                  <Text style={styles.updateButtonText}>Update</Text>
                )}
              </TouchableOpacity>
            </View>
          </View>

          {/* Admin Password Section */}
          <View style={styles.passwordSection}>
            <Text style={styles.sectionTitle}>Admin Password</Text>
            
            <View style={styles.currentPasswordBox}>
              <Text style={styles.currentPasswordLabel}>Current:</Text>
              <Text style={styles.currentPasswordText}>{currentAdminPassword}</Text>
            </View>

            <View style={styles.updateRow}>
              <TextInput
                style={styles.input}
                value={newAdminPassword}
                onChangeText={setNewAdminPassword}
                placeholder="New admin password"
                autoCapitalize="none"
                autoCorrect={false}
                secureTextEntry={false}
              />
              <TouchableOpacity
                style={[styles.updateButton, isLoadingAdmin && styles.buttonDisabled]}
                onPress={handleUpdateAdminPassword}
                disabled={isLoadingAdmin}
              >
                {isLoadingAdmin ? (
                  <ActivityIndicator size="small" color="#FFFFFF" />
                ) : (
                  <Text style={styles.updateButtonText}>Update</Text>
                )}
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
  },
  content: {
    flex: 1,
    paddingHorizontal: 24,
    paddingVertical: 20,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 16,
    fontSize: 16,
    color: '#8E8E93',
    fontFamily: 'CourierPrime-Regular',
  },
  passwordSection: {
    marginBottom: 32,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#000000',
    marginBottom: 16,
    fontFamily: 'CourierPrime-Bold',
  },
  currentPasswordBox: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  currentPasswordLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#666666',
    marginRight: 8,
    fontFamily: 'CourierPrime-Bold',
  },
  currentPasswordText: {
    fontSize: 16,
    color: '#000000',
    fontFamily: 'CourierPrime-Regular',
    flex: 1,
  },
  updateRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  input: {
    flex: 1,
    height: 48,
    borderWidth: 1,
    borderColor: '#007AFF',
    borderRadius: 8,
    paddingHorizontal: 16,
    fontSize: 16,
    backgroundColor: '#FFFFFF',
    fontFamily: 'CourierPrime-Regular',
  },
  updateButton: {
    height: 48,
    paddingHorizontal: 20,
    backgroundColor: '#007AFF',
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
    minWidth: 100,
  },
  updateButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
    fontFamily: 'CourierPrime-Regular',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
});

