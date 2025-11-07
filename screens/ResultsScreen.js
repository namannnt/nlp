import React from 'react';
import { View, StyleSheet, ScrollView, Alert } from 'react-native';
import { Text, Card, IconButton, Button, Appbar } from 'react-native-paper';
import * as Speech from 'expo-speech';
import * as Sharing from 'expo-sharing';
import * as FileSystem from 'expo-file-system';

export default function ResultsScreen({ navigation, route }) {
  const { 
    originalText, 
    simplifiedText, 
    readabilityScore, 
    originalScore, 
    improvement,
    wordCountOriginal,
    wordCountFinal 
  } = route.params;

  const handleSpeak = () => {
    Speech.speak(simplifiedText, {
      language: 'en-US',
      pitch: 1.0,
      rate: 0.8,
    });
  };

  const handleDownload = async () => {
    try {
      const content = `ORIGINAL TEXT:\n${originalText}\n\nSIMPLIFIED TEXT:\n${simplifiedText}\n\nREADABILITY SCORE: ${readabilityScore}`;
      
      const fileUri = FileSystem.documentDirectory + `simplified_${Date.now()}.txt`;
      await FileSystem.writeAsStringAsync(fileUri, content);
      
      if (await Sharing.isAvailableAsync()) {
        await Sharing.shareAsync(fileUri);
      } else {
        Alert.alert('Success', 'File saved to device');
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to save file');
    }
  };

  const getReadabilityLabel = (score) => {
    if (score > 80) return { label: 'Very Easy', color: '#4caf50' };
    if (score > 60) return { label: 'Easy', color: '#8bc34a' };
    if (score > 40) return { label: 'Moderate', color: '#ff9800' };
    if (score > 20) return { label: 'Hard', color: '#f44336' };
    return { label: 'Very Hard', color: '#d32f2f' };
  };

  return (
    <View style={styles.container}>
      <Appbar.Header style={styles.header}>
        <Appbar.BackAction onPress={() => navigation.navigate('Main')} color="white" />
        <Appbar.Content 
          title="Results" 
          titleStyle={styles.headerTitle}
        />
        <Appbar.Action 
          icon="account-circle" 
          onPress={() => {}} 
          iconColor="white"
        />
      </Appbar.Header>

      <ScrollView style={styles.content} contentContainerStyle={styles.contentContainer}>
        <View style={styles.resultsHeader}>
          <Text variant="headlineSmall" style={styles.resultsTitle}>
            Results
          </Text>
          <View style={styles.actionButtons}>
            <IconButton
              icon="volume-high"
              mode="contained-tonal"
              onPress={handleSpeak}
              size={20}
              containerColor="#E8E0FF"
              iconColor="#7C4DFF"
            />
            <IconButton
              icon="download"
              mode="contained-tonal"
              onPress={handleDownload}
              size={20}
              containerColor="#E8E0FF"
              iconColor="#7C4DFF"
            />
          </View>
        </View>



        <Card style={styles.resultCard}>
          <Card.Content>
            <Text variant="titleMedium" style={styles.cardTitle}>
              Original Text
            </Text>
            <View style={styles.textContainer}>
              {originalText.split('\n\n').map((paragraph, index) => (
                <Text key={index} variant="bodyMedium" style={[styles.originalText, index > 0 && styles.paragraphSpacing]}>
                  {paragraph}
                </Text>
              ))}
            </View>
          </Card.Content>
        </Card>

        <Card style={styles.resultCard}>
          <Card.Content>
            <Text variant="titleMedium" style={styles.cardTitle}>
              Simplified Text
            </Text>
            <View style={styles.textContainer}>
              {simplifiedText.split('\n\n').map((paragraph, index) => (
                <Text key={index} variant="bodyMedium" style={[styles.simplifiedTextResult, index > 0 && styles.paragraphSpacing]}>
                  {paragraph}
                </Text>
              ))}
            </View>
            
            <View style={styles.scoreSection}>
              <Text variant="bodySmall" style={styles.scoreLabel}>
                Readability Analysis
              </Text>
              
              <View style={styles.scoreComparison}>
                <View style={styles.scoreItem}>
                  <Text variant="bodySmall" style={styles.scoreItemLabel}>Original</Text>
                  <Text variant="titleMedium" style={[styles.scoreItemValue, { color: '#f44336' }]}>
                    {originalScore || 'N/A'}
                  </Text>
                </View>
                
                <View style={styles.scoreArrow}>
                  <Text style={styles.arrowText}>→</Text>
                </View>
                
                <View style={styles.scoreItem}>
                  <Text variant="bodySmall" style={styles.scoreItemLabel}>Simplified</Text>
                  <Text variant="titleMedium" style={[styles.scoreItemValue, { color: '#4caf50' }]}>
                    {readabilityScore}
                  </Text>
                </View>
              </View>
              
              {improvement && improvement > 0 && (
                <View style={styles.improvementBadge}>
                  <Text variant="bodySmall" style={styles.improvementText}>
                    +{improvement} points improvement
                  </Text>
                </View>
              )}
              
              <View style={styles.scoreDisplay}>
                <Text variant="bodySmall" style={styles.scoreDescription}>
                  {getReadabilityLabel(readabilityScore).label}
                </Text>
              </View>
              
              <View style={styles.scoreBar}>
                <View 
                  style={[
                    styles.scoreProgress, 
                    { 
                      width: `${readabilityScore}%`,
                      backgroundColor: getReadabilityLabel(readabilityScore).color 
                    }
                  ]} 
                />
              </View>
              
              {wordCountOriginal && wordCountFinal && (
                <View style={styles.wordCountSection}>
                  <Text variant="bodySmall" style={styles.wordCountLabel}>
                    Word Count: {wordCountOriginal} → {wordCountFinal} 
                    ({wordCountOriginal - wordCountFinal > 0 ? '-' : '+'}{Math.abs(wordCountOriginal - wordCountFinal)} words)
                  </Text>
                </View>
              )}
            </View>
          </Card.Content>
        </Card>

        <Button
          mode="outlined"
          onPress={() => navigation.navigate('Main')}
          style={styles.backButton}
          textColor="#7C4DFF"
        >
          Process Another Text
        </Button>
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
  resultsHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 24,
  },
  resultsTitle: {
    color: '#333',
    fontWeight: 'bold',
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 8,
  },
  fileInfoCard: {
    backgroundColor: '#F0EBFF',
    borderRadius: 12,
    elevation: 1,
    marginBottom: 16,
  },
  fileLabel: {
    color: '#666',
    marginBottom: 4,
  },
  fileName: {
    color: '#7C4DFF',
    fontWeight: '600',
  },
  resultCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    elevation: 2,
    marginBottom: 16,
    shadowColor: '#7C4DFF',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
  },
  cardTitle: {
    color: '#333',
    fontWeight: '600',
    marginBottom: 12,
  },
  textContainer: {
    backgroundColor: '#F8F9FA',
    borderRadius: 8,
    padding: 16,
    marginBottom: 16,
  },
  originalText: {
    color: '#555',
    lineHeight: 22,
  },
  simplifiedTextResult: {
    color: '#333',
    lineHeight: 24,
  },
  paragraphSpacing: {
    marginTop: 16,
  },
  scoreSection: {
    backgroundColor: '#F0EBFF',
    borderRadius: 8,
    padding: 16,
    alignItems: 'center',
  },
  scoreLabel: {
    color: '#666',
    marginBottom: 8,
  },
  scoreComparison: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 12,
  },
  scoreItem: {
    alignItems: 'center',
    flex: 1,
  },
  scoreItemLabel: {
    color: '#666',
    marginBottom: 4,
  },
  scoreItemValue: {
    fontWeight: 'bold',
  },
  scoreArrow: {
    marginHorizontal: 16,
  },
  arrowText: {
    fontSize: 20,
    color: '#7C4DFF',
    fontWeight: 'bold',
  },
  improvementBadge: {
    backgroundColor: '#e8f5e8',
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 4,
    alignSelf: 'center',
    marginBottom: 8,
  },
  improvementText: {
    color: '#4caf50',
    fontWeight: '600',
  },
  scoreDisplay: {
    alignItems: 'center',
    marginBottom: 12,
  },
  scoreDescription: {
    color: '#7C4DFF',
    fontWeight: '500',
  },
  wordCountSection: {
    marginTop: 8,
    alignItems: 'center',
  },
  wordCountLabel: {
    color: '#666',
    fontStyle: 'italic',
  },
  scoreBar: {
    width: '100%',
    height: 8,
    backgroundColor: '#E0E0E0',
    borderRadius: 4,
    overflow: 'hidden',
  },
  scoreProgress: {
    height: '100%',
    borderRadius: 4,
  },
  backButton: {
    borderColor: '#7C4DFF',
    borderWidth: 1,
    borderRadius: 8,
    marginTop: 16,
  },
});