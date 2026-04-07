# Frontend Setup Guide

React Native + Expo cross-platform chatbot application for TERRAIN employees.

## 📋 Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Building for Production](#building-for-production)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

## 🔍 Overview

The frontend provides a cross-platform interface for:
- **Web Application** - Browser-based access
- **Mobile Application** - iOS and Android support (future)
- Document viewing and management
- AI chatbot interaction
- Conversation history
- Admin features (logs, analytics)

**Tech Stack:**
- React Native 0.81
- Expo 54
- TypeScript
- React Navigation 7
- Axios for API calls
- React Native WebView for document viewing

## ✅ Prerequisites

Before setting up the frontend, ensure you have:

- **Node.js v18 or higher** - [Download](https://nodejs.org/)
  ```bash
  node --version  # Should be 18+
  ```

- **npm** (comes with Node.js)
  ```bash
  npm --version
  ```

- **Expo CLI** (installed globally - optional but recommended)
  ```bash
  npm install -g expo-cli
  ```

- **Git** - [Download](https://git-scm.com/)

### For Mobile Development (Optional)

- **iOS Development** (macOS only):
  - Xcode from Mac App Store
  - iOS Simulator

- **Android Development**:
  - Android Studio
  - Android Emulator or physical device

## 🛠️ Installation

### 1. Navigate to Frontend Directory

```bash
cd frontend/chatbot-app
```

### 2. Install Dependencies

```bash
npm install
```

This will install all required packages including:
- `expo` - React Native framework
- `react-navigation` - Navigation library
- `axios` - HTTP client
- `react-native-webview` - WebView component
- TypeScript and testing dependencies

### 3. Verify Installation

```bash
npm list --depth=0
```

You should see all packages from `package.json` installed.

## ⚙️ Configuration

### 1. Update Backend URL

Edit the API configuration to point to your backend:

**For Development:**
Create or edit `src/config/api.ts`:

```typescript
export const API_CONFIG = {
  baseURL: 'http://localhost:5000',  // Local backend
  timeout: 30000,
};
```

**For Production:**
Update to your deployed Firebase function URL:

```typescript
export const API_CONFIG = {
  baseURL: 'https://us-central1-team89-chatbot-dev.cloudfunctions.net',
  timeout: 30000,
};
```

### 2. Configure Firebase (Optional)

If using Firebase SDK directly in the frontend:

1. Get your Firebase config from [Firebase Console](https://console.firebase.google.com/)
2. Project Settings → General → Your apps → Web app
3. Copy the configuration
4. Add to your config file (e.g., `src/config/firebase.ts`)

### 3. App Configuration

The `app.json` file contains Expo configuration:

```json
{
  "expo": {
    "name": "TERRAIN Chatbot",
    "slug": "terrain-chatbot",
    "version": "1.0.0",
    "platforms": ["ios", "android", "web"],
    "icon": "./assets/icon.png",
    "splash": {
      "image": "./assets/splash.png",
      "resizeMode": "contain",
      "backgroundColor": "#ffffff"
    }
  }
}
```

## 🚀 Running the Application

### Quick Start

```bash
# Start the development server
npm start
```

This opens the Expo DevTools in your browser. From there, you can:
- Press `w` - Open in web browser
- Press `i` - Open in iOS simulator (macOS only)
- Press `a` - Open in Android emulator
- Scan QR code - Open on physical device with Expo Go app

### Running on Specific Platforms

#### Web (Recommended for Development)

```bash
npm run web
```

The app will open in your default browser at `http://localhost:19006` (or another available port).

**Features:**
- Hot reloading - Changes appear instantly
- Browser DevTools - Inspect elements, check console
- Responsive design - Test different screen sizes

#### iOS Simulator (macOS only)

```bash
npm run ios
```

**Requirements:**
- Xcode must be installed
- iOS Simulator must be set up
- macOS operating system

#### Android Emulator

```bash
npm run android
```

**Requirements:**
- Android Studio installed
- Android Emulator configured and running
- Or physical Android device connected via USB

#### Physical Device

1. Install **Expo Go** app from App Store (iOS) or Play Store (Android)
2. Run `npm start`
3. Scan the QR code with:
   - **iOS**: Camera app
   - **Android**: Expo Go app

### Development Tips

**Enable Hot Reloading:**
- Press `r` in terminal to reload
- Shake device to open developer menu
- Enable "Fast Refresh" in settings

**Clear Cache:**
```bash
# Clear Expo cache and restart
npm start -- --clear

# Or using expo directly
expo start -c
```

## 🏗️ Building for Production

### Web Build

Build a production-ready web application:

```bash
npm run build:web
```

This creates an optimized build in the `dist/` directory.

**Output:**
- Static HTML, CSS, and JavaScript files
- Optimized for production deployment
- Ready for Firebase Hosting or any web server

### Preview Production Build Locally

After building, you can test the production build:

```bash
# Install a simple HTTP server
npm install -g serve

# Serve the dist folder
serve dist
```

### Deploying to Firebase Hosting

From the **root directory** of the project:

```bash
# Build and deploy
npm run deploy:hosting
```

Or manually:

```bash
# Build frontend
npm run build:web

# Deploy to Firebase (from root directory)
cd ../..
firebase deploy --only hosting
```

### Mobile Builds (Future)

For production iOS and Android apps:

```bash
# iOS build (requires Apple Developer account)
expo build:ios

# Android build
expo build:android
```

Note: Mobile builds are planned for future sprints.

## 🧪 Testing

### Run All Tests

```bash
npm test
```

This runs all test files using Jest.

### Watch Mode

Run tests in watch mode for development:

```bash
npm run test:watch
```

Tests will re-run automatically when files change.

### Test Coverage

```bash
npm test -- --coverage
```

Generates a coverage report showing which code is tested.

### Testing Structure

```
tests/
├── setup.js              # Test configuration
├── components/
│   ├── Button.test.tsx
│   └── ChatMessage.test.tsx
└── screens/
    ├── ChatScreen.test.tsx
    └── DocumentScreen.test.tsx
```

### Writing Tests

Example test file:

```typescript
import { render, fireEvent } from '@testing-library/react-native';
import ChatScreen from '../src/screens/ChatScreen';

describe('ChatScreen', () => {
  it('renders correctly', () => {
    const { getByText } = render(<ChatScreen />);
    expect(getByText('Send')).toBeTruthy();
  });

  it('sends message on button press', () => {
    const { getByText, getByPlaceholderText } = render(<ChatScreen />);
    const input = getByPlaceholderText('Type a message...');
    const sendButton = getByText('Send');

    fireEvent.changeText(input, 'Hello');
    fireEvent.press(sendButton);

    // Add assertions
  });
});
```

## 📁 Project Structure

```
frontend/chatbot-app/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Button.tsx
│   │   ├── ChatMessage.tsx
│   │   └── DocumentCard.tsx
│   ├── screens/            # Main screen components
│   │   ├── ChatScreen.tsx
│   │   ├── DocumentsScreen.tsx
│   │   ├── ConversationsScreen.tsx
│   │   └── LoginScreen.tsx
│   ├── navigation/         # Navigation configuration
│   │   └── AppNavigator.tsx
│   ├── services/           # API and business logic
│   │   ├── api.ts
│   │   └── chatService.ts
│   ├── utils/              # Utility functions
│   │   └── helpers.ts
│   ├── types/              # TypeScript type definitions
│   │   └── index.ts
│   └── config/             # Configuration files
│       └── api.ts
├── assets/                 # Images, fonts, etc.
│   ├── icon.png
│   └── splash.png
├── tests/                  # Test files
├── App.tsx                 # Root component
├── index.ts                # Entry point
├── app.json               # Expo configuration
├── package.json           # Dependencies and scripts
├── tsconfig.json          # TypeScript configuration
└── README.md              # This file
```

## 🎨 Development Guidelines

### Code Style

- Use TypeScript for type safety
- Follow React hooks best practices
- Use functional components (no class components)
- Keep components small and focused

### File Naming

- Components: PascalCase (e.g., `ChatScreen.tsx`)
- Utilities: camelCase (e.g., `helpers.ts`)
- Constants: UPPER_SNAKE_CASE (e.g., `API_CONFIG`)

### Component Structure

```typescript
import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet } from 'react-native';

interface Props {
  title: string;
  onPress?: () => void;
}

const MyComponent: React.FC<Props> = ({ title, onPress }) => {
  const [state, setState] = useState<string>('');

  useEffect(() => {
    // Effect logic
  }, []);

  return (
    <View style={styles.container}>
      <Text>{title}</Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 20,
  },
});

export default MyComponent;
```

## 🔧 Troubleshooting

### Common Issues

#### Metro Bundler Won't Start

**Problem:** `Error: listen EADDRINUSE: address already in use`

**Solution:**
```bash
# Kill the process using the port
lsof -i :19000  # Find process ID
kill -9 <PID>   # Kill the process

# Or start with a different port
npm start -- --port 19001
```

#### Dependencies Installation Fails

**Problem:** `npm install` fails with errors

**Solution:**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

#### TypeScript Errors

**Problem:** Type errors in IDE or during build

**Solution:**
```bash
# Restart TypeScript server (in VS Code)
# Command Palette: TypeScript: Restart TS Server

# Check tsconfig.json is correct
# Ensure all @types packages are installed
npm install --save-dev @types/react @types/react-native
```

#### Expo Go App Won't Connect

**Problem:** Can't scan QR code or app won't load

**Solution:**
- Ensure phone and computer are on the same WiFi network
- Try tunnel mode: `npm start -- --tunnel`
- Check firewall settings
- Update Expo Go app to latest version

#### Web Build Fails

**Problem:** `npm run build:web` fails

**Solution:**
```bash
# Clear Expo cache
expo start -c

# Clear dist folder
rm -rf dist

# Try build again
npm run build:web
```

#### API Connection Issues

**Problem:** Can't connect to backend

**Solution:**
1. Verify backend is running: `curl http://localhost:5000/health`
2. Check API URL in config matches backend
3. For web, ensure CORS is configured in backend
4. Check network inspector in browser DevTools

#### Slow Performance

**Problem:** App is slow or laggy

**Solution:**
- Enable production mode for testing: `expo start --no-dev`
- Optimize images (compress, use appropriate formats)
- Use `React.memo` for expensive components
- Check for unnecessary re-renders with React DevTools

#### iOS Simulator Issues (macOS)

**Problem:** iOS simulator won't open or crashes

**Solution:**
```bash
# Reset simulator
xcrun simctl erase all

# Or delete and recreate simulator in Xcode
# Xcode → Window → Devices and Simulators
```

#### Android Emulator Issues

**Problem:** Android emulator won't start or is slow

**Solution:**
1. Increase emulator RAM in Android Studio
2. Enable hardware acceleration
3. Use a newer emulator image (Pixel 5 or 6)
4. Check Android Studio SDK is up to date

### Environment Issues

#### Node Version Mismatch

**Problem:** "This project requires Node.js version 18 or higher"

**Solution:**
```bash
# Check Node version
node --version

# Install nvm (Node Version Manager)
# Then install correct version
nvm install 18
nvm use 18
```

#### Expo Version Conflicts

**Problem:** Version mismatch between Expo packages

**Solution:**
```bash
# Use Expo's upgrade helper
expo upgrade

# Or manually update all Expo packages
npm install expo@latest
npx expo install --fix
```

## 📱 Platform-Specific Notes

### Web Platform

- Tested on Chrome, Firefox, Safari, Edge
- Responsive design supports mobile and desktop browsers
- Use browser DevTools for debugging
- Service Workers not yet implemented (future PWA support)

### iOS Platform

- Minimum iOS version: 13.0
- Requires physical device or simulator for testing
- Dark mode supported automatically
- Safe area handling built-in

### Android Platform

- Minimum Android version: 5.0 (API level 21)
- Tested on Android 11+
- Material Design components
- Back button handling implemented

## 🔗 Additional Resources

- [React Native Documentation](https://reactnative.dev/docs/getting-started)
- [Expo Documentation](https://docs.expo.dev/)
- [React Navigation Guide](https://reactnavigation.org/docs/getting-started)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Main Project README](../../README.md)
- [Backend Setup Guide](../../backend/README.md)

## 💡 Development Best Practices

1. **Test on multiple platforms** - Web, iOS, Android behave differently
2. **Use TypeScript** - Catch errors before runtime
3. **Keep components pure** - Easier to test and maintain
4. **Optimize images** - Compress and use appropriate sizes
5. **Handle errors gracefully** - Show user-friendly error messages
6. **Use environment variables** - Never hardcode API URLs or keys
7. **Write tests** - Test critical user flows and components
8. **Monitor performance** - Use React DevTools Profiler

## 🎯 Next Steps

After setup, you can:

1. **Start developing**: Make changes and see them live with hot reload
2. **Explore the codebase**: Understand the component structure
3. **Run tests**: Ensure everything works as expected
4. **Connect to backend**: Test full integration with backend API
5. **Build features**: Implement new functionality

## 💬 Need Help?

- Check the [main README](../../README.md) for overall project info
- Review [API Documentation](../../docs/API-DOCUMENTATION.md) for backend integration
- Check [Backend Setup Guide](../../backend/README.md) for backend issues
- Contact Team 89 for project-specific questions

---

**Happy Coding! 🚀**
