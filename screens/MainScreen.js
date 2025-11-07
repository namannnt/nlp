import React, { useState } from 'react';
import { View, StyleSheet, ScrollView, Alert } from 'react-native';
import { Text, TextInput, Button, Card, IconButton, Appbar } from 'react-native-paper';

export default function MainScreen({ navigation }) {
  const [inputText, setInputText] = useState('');

  const handleProcessText = () => {
    if (!inputText.trim()) {
      Alert.alert('Warning', 'Please enter some text to simplify');
      return;
    }

    // Navigate to login first, then processing
    navigation.navigate('Login', { 
      inputText,
      type: 'text'
    });
  };



  return (
    <View style={styles.container}>
      <Appbar.Header style={styles.header}>
        <Appbar.Content 
          title="SimplifyRead" 
          titleStyle={styles.headerTitle}
        />
        <Appbar.Action 
          icon="download" 
          onPress={() => navigation.navigate('Downloads')} 
          iconColor="white"
        />
        <Appbar.Action 
          icon="help-circle-outline" 
          onPress={() => Alert.alert('Help', 'Enter your text and click "Simplify Text" to get started!')} 
          iconColor="white"
        />
      </Appbar.Header>

      <ScrollView style={styles.content} contentContainerStyle={styles.contentContainer}>
        <View style={styles.headerSection}>
          <Text variant="headlineMedium" style={styles.appTitle}>
            SimplifyRead
          </Text>
          <Text variant="bodyMedium" style={styles.subtitle}>
            Transform complex text into simple English
          </Text>
        </View>

        <Card style={styles.mainCard}>
          <Card.Content>
            <View style={styles.textSection}>
              <View style={styles.iconSection}>
                <IconButton
                  icon="text-box-outline"
                  size={48}
                  iconColor="#7C4DFF"
                  style={styles.textIcon}
                />
                <Text variant="titleLarge" style={styles.mainTitle}>
                  Enter Your Text
                </Text>
                <Text variant="bodyMedium" style={styles.mainSubtitle}>
                  Type or paste complex text to simplify it
                </Text>
              </View>

              <TextInput
                mode="outlined"
                multiline
                numberOfLines={8}
                value={inputText}
                onChangeText={setInputText}
                placeholder="Type or paste your complex text here...

For example:
• Academic papers or research documents
• Legal documents or contracts  
• Technical manuals or instructions
• Business reports or proposals
• Any text that seems too complicated"
                style={styles.textInput}
                outlineColor="#E0E0E0"
                activeOutlineColor="#7C4DFF"
              />
              
              <View style={styles.buttonSection}>
                <Button
                  mode="contained"
                  onPress={handleProcessText}
                  disabled={!inputText.trim()}
                  style={styles.simplifyButton}
                  buttonColor="#7C4DFF"
                  icon="auto-fix"
                >
                  Simplify Text
                </Button>
                
                {inputText.trim() && (
                  <Text variant="bodySmall" style={styles.wordCount}>
                    {inputText.trim().split(/\s+/).length} words
                  </Text>
                )}
              </View>
            </View>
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
    paddingBottom: 32,
  },
  headerSection: {
    alignItems: 'center',
    marginBottom: 32,
    marginTop: 20,
  },
  appTitle: {
    color: '#7C4DFF',
    fontWeight: 'bold',
    marginBottom: 8,
  },
  subtitle: {
    color: '#666',
    textAlign: 'center',
  },
  mainCard: {
    backgroundColor: 'white',
    borderRadius: 16,
    elevation: 2,
    shadowColor: '#7C4DFF',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
  },
  iconSection: {
    alignItems: 'center',
    marginBottom: 32,
  },
  textIcon: {
    backgroundColor: '#F0EBFF',
    marginBottom: 16,
  },
  mainTitle: {
    color: '#333',
    fontWeight: 'bold',
    marginBottom: 8,
  },
  mainSubtitle: {
    color: '#666',
    textAlign: 'center',
    marginBottom: 8,
  },
  textSection: {
    paddingVertical: 8,
  },
  textInput: {
    backgroundColor: 'white',
    marginBottom: 20,
    borderRadius: 8,
    minHeight: 200,
  },
  buttonSection: {
    alignItems: 'center',
  },
  simplifyButton: {
    borderRadius: 8,
    paddingVertical: 4,
    minWidth: 200,
  },
  wordCount: {
    color: '#666',
    marginTop: 8,
    fontStyle: 'italic',
  },
});