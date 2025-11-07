import React, { useEffect, useState } from 'react';
import { View, StyleSheet, Alert } from 'react-native';
import { Text, ProgressBar, Card, Appbar } from 'react-native-paper';
import { processText, checkServerHealth } from '../services/textSimplifier';

export default function ProcessingScreen({ navigation, route }) {
  const { inputText } = route.params;
  const [progress, setProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState('Initializing...');

  useEffect(() => {
    processContent();
  }, []);

  const processContent = async () => {
    try {
      // Check server health first
      setCurrentStep('Connecting to processing server...');
      setProgress(0.1);
      await new Promise(resolve => setTimeout(resolve, 500));

      const healthCheck = await checkServerHealth();
      if (!healthCheck.healthy) {
        setCurrentStep('Server unavailable, using offline processing...');
        await new Promise(resolve => setTimeout(resolve, 1000));
      }

      setCurrentStep('Analyzing text complexity...');
      setProgress(0.2);
      await new Promise(resolve => setTimeout(resolve, 800));

      setCurrentStep('Breaking down complex words...');
      setProgress(0.4);
      await new Promise(resolve => setTimeout(resolve, 600));

      setCurrentStep('Applying simplification algorithms...');
      setProgress(0.6);
      await new Promise(resolve => setTimeout(resolve, 500));

      setCurrentStep('Correcting grammar and style...');
      setProgress(0.8);
      
      // Use the complete processing function from your Python backend
      const result = await processText(inputText);

      setCurrentStep('Finalizing results...');
      setProgress(0.95);
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setProgress(1.0);

      // Navigate to results with all the data from your Python backend
      navigation.replace('Results', {
        originalText: result.originalText,
        simplifiedText: result.finalText,
        readabilityScore: result.readabilityScore,
        originalScore: result.originalScore,
        improvement: result.improvement,
        wordCountOriginal: result.wordCountOriginal,
        wordCountFinal: result.wordCountFinal,
      });

    } catch (error) {
      console.error('Processing error:', error);
      
      Alert.alert(
        'Processing Error',
        `Failed to process text: ${error.message}\n\nPlease make sure the Python server is running.`,
        [
          { text: 'Go Back', onPress: () => navigation.goBack() },
          { text: 'Retry', onPress: () => processContent() }
        ]
      );
    }
  };

  return (
    <View style={styles.container}>
      <Appbar.Header style={styles.header}>
        <Appbar.Content 
          title="Processing" 
          titleStyle={styles.headerTitle}
        />
      </Appbar.Header>

      <View style={styles.content}>
        <Card style={styles.processingCard}>
          <Card.Content style={styles.cardContent}>
            <View style={styles.iconContainer}>
              <Text style={styles.processingIcon}>⚡</Text>
            </View>
            
            <Text variant="headlineSmall" style={styles.processingTitle}>
              Processing Your Content
            </Text>
            
            <Text variant="bodyMedium" style={styles.processingSubtitle}>
              Please wait while we simplify your text...
            </Text>
            
            <View style={styles.progressSection}>
              <ProgressBar 
                progress={progress} 
                color="#7C4DFF"
                style={styles.progressBar}
              />
              <Text variant="bodySmall" style={styles.progressText}>
                {Math.round(progress * 100)}% Complete
              </Text>
            </View>
            
            <Text variant="bodySmall" style={styles.currentStep}>
              {currentStep}
            </Text>
          </Card.Content>
        </Card>
      </View>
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
    justifyContent: 'center',
    padding: 20,
  },
  processingCard: {
    backgroundColor: 'white',
    borderRadius: 16,
    elevation: 4,
    shadowColor: '#7C4DFF',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 12,
  },
  cardContent: {
    padding: 32,
    alignItems: 'center',
  },
  iconContainer: {
    backgroundColor: '#F0EBFF',
    borderRadius: 50,
    width: 80,
    height: 80,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 24,
  },
  processingIcon: {
    fontSize: 32,
  },
  processingTitle: {
    color: '#333',
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 8,
  },
  processingSubtitle: {
    color: '#666',
    textAlign: 'center',
    marginBottom: 32,
  },
  progressSection: {
    width: '100%',
    marginBottom: 24,
  },
  progressBar: {
    height: 8,
    borderRadius: 4,
    backgroundColor: '#E8E0FF',
    marginBottom: 12,
  },
  progressText: {
    color: '#7C4DFF',
    textAlign: 'center',
    fontWeight: '600',
  },
  currentStep: {
    color: '#666',
    textAlign: 'center',
    fontStyle: 'italic',
  },
});