import React, { useState } from 'react';
import { View, StyleSheet, ScrollView, Alert } from 'react-native';
import { Text, TextInput, Button, Card, Appbar } from 'react-native-paper';
import { simplifyText } from '../services/textSimplifier';

export default function LoginScreen({ navigation, route }) {
  const { inputText } = route.params;
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    if (!email.trim() || !password.trim()) {
      Alert.alert('Error', 'Please enter both email and password');
      return;
    }

    setLoading(true);

    try {
      // Simulate login process
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Process the text after login
      const result = await simplifyText(inputText, 'B1');
      
      // Navigate to results
      navigation.navigate('Results', {
        originalText: inputText,
        simplifiedText: result.text,
        readabilityScore: result.score,
        originalScore: result.originalScore,
        improvement: result.improvement,
        wordCountOriginal: result.wordCountOriginal,
        wordCountFinal: result.wordCountSimplified
      });
    } catch (error) {
      Alert.alert('Error', 'Failed to process text. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <Appbar.Header style={styles.header}>
        <Appbar.BackAction onPress={() => navigation.goBack()} color="white" />
        <Appbar.Content 
          title="Login" 
          titleStyle={styles.headerTitle}
        />
      </Appbar.Header>

      <ScrollView style={styles.content} contentContainerStyle={styles.contentContainer}>
        <Card style={styles.loginCard}>
          <Card.Content>
            <Text variant="headlineSmall" style={styles.title}>
              Welcome Back
            </Text>
            <Text variant="bodyMedium" style={styles.subtitle}>
              Sign in to continue text simplification
            </Text>

            <TextInput
              mode="outlined"
              label="Email"
              value={email}
              onChangeText={setEmail}
              keyboardType="email-address"
              autoCapitalize="none"
              style={styles.input}
              outlineColor="#E0E0E0"
              activeOutlineColor="#7C4DFF"
            />

            <TextInput
              mode="outlined"
              label="Password"
              value={password}
              onChangeText={setPassword}
              secureTextEntry
              style={styles.input}
              outlineColor="#E0E0E0"
              activeOutlineColor="#7C4DFF"
            />

            <Button
              mode="contained"
              onPress={handleLogin}
              loading={loading}
              disabled={loading || !email.trim() || !password.trim()}
              style={styles.loginButton}
              buttonColor="#7C4DFF"
            >
              {loading ? 'Processing...' : 'Login & Process Text'}
            </Button>

            <Button
              mode="text"
              onPress={() => Alert.alert('Demo', 'Use any email and password for demo')}
              style={styles.demoButton}
              textColor="#7C4DFF"
            >
              Demo Mode
            </Button>
          </Card.Content>
        </Card>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F3FF',
  },
  header: {
    backgroundColor: '#7C4DFF',
    elevation: 0,
  },
  headerTitle: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: 20,
  },
  content: {
    flex: 1,
  },
  contentContainer: {
    padding: 20,
    paddingTop: 40,
  },
  loginCard: {
    backgroundColor: 'white',
    borderRadius: 16,
    elevation: 2,
    shadowColor: '#7C4DFF',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
  },
  title: {
    color: '#333',
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 8,
  },
  subtitle: {
    color: '#666',
    textAlign: 'center',
    marginBottom: 32,
  },
  input: {
    backgroundColor: 'white',
    marginBottom: 16,
  },
  loginButton: {
    borderRadius: 8,
    paddingVertical: 4,
    marginTop: 16,
  },
  demoButton: {
    marginTop: 8,
  },
});